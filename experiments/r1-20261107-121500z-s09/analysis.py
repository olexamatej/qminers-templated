"""Train-only consumer for D02 causal snapshots; never reads the market tape."""
from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path

import numpy as np

DATASET = '362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940'
TRAIN_START_US = 8661
TRAIN_END_US = 7_200_000_000
GRID_US = 100_000
BLOCK_US = 2_400_000_000
BOOTSTRAP_US = 60_000_000
SEED = 20261107
RESAMPLES = 2000
HORIZONS_US = (100_000, 1_000_000, 5_000_000)
FIELDS = ('time_us', 'source_time_us', 'mid', 'bid_qty', 'ask_qty', 'missing')


@dataclass(frozen=True)
class CausalSeries:
    time_us: np.ndarray
    source_time_us: np.ndarray
    mid: np.ndarray
    bid_qty: np.ndarray
    ask_qty: np.ndarray
    missing: np.ndarray


def touch_imbalance(bid_qty: np.ndarray, ask_qty: np.ndarray) -> np.ndarray:
    """Quantities must sum all individual orders at each side's best price."""
    bid, ask = np.broadcast_arrays(np.asarray(bid_qty, float), np.asarray(ask_qty, float))
    total = bid + ask
    valid = np.isfinite(bid) & np.isfinite(ask) & (bid > 0) & (ask > 0) & np.isfinite(total)
    return np.divide(bid - ask, total, out=np.full(total.shape, np.nan), where=valid)


def asof_targets(series: CausalSeries, horizon_us: int, end_us: int) -> tuple[np.ndarray, dict]:
    """No interpolation, endpoint backfill, or extrapolation beyond artifact coverage."""
    times = series.time_us
    if horizon_us <= 0:
        raise ValueError('horizon must be positive')
    due = times + horizon_us
    indices = np.searchsorted(times, due, side='right') - 1
    safe = np.maximum(indices, 0)
    purged = due >= end_us
    covered = (indices >= 0) & (due <= times[-1]) if len(times) else np.zeros(0, bool)
    target_ok = covered & ~purged
    if len(times):
        target_ok &= ~series.missing[safe] & np.isfinite(series.mid[safe])
    delta = np.full(len(times), np.nan)
    delta[target_ok] = series.mid[safe[target_ok]] - series.mid[target_ok]
    return delta, {'purged': purged, 'uncovered': ~covered & ~purged,
                   'missing_endpoint': covered & ~purged & ~target_ok}


def _metrics_from_sums(sums: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    n, sx, sy, sxx, syy, sxy, signed = np.moveaxis(sums, -1, 0)
    with np.errstate(divide='ignore', invalid='ignore'):
        mean = signed / n
        vx, vy = sxx - sx * sx / n, syy - sy * sy / n
        corr = (sxy - sx * sy / n) / np.sqrt(np.maximum(vx, 0) * np.maximum(vy, 0))
    corr = np.where((n >= 2) & (vx > 0) & (vy > 0), np.clip(corr, -1, 1), np.nan)
    return mean, corr


def block_bootstrap(times: np.ndarray, x: np.ndarray, y: np.ndarray,
                    start_us: int, end_us: int) -> dict:
    """Resample fixed wall-clock 60s bins, including empty bins, as paired clusters."""
    nblocks = (end_us - start_us + BOOTSTRAP_US - 1) // BOOTSTRAP_US
    groups = (times - start_us) // BOOTSTRAP_US
    # Fixed centering preserves every resample's correlation and avoids cancellation.
    xc, yc = (x - x.mean(), y - y.mean()) if len(x) else (x, y)
    values = (np.ones(len(x)), xc, yc, xc*xc, yc*yc, xc*yc, np.sign(x)*y)
    sums = np.stack([np.bincount(groups, weights=v, minlength=nblocks) for v in values], axis=1)
    rng = np.random.default_rng(SEED)
    draws = rng.integers(0, nblocks, size=(RESAMPLES, nblocks))
    means, correlations = _metrics_from_sums(sums[draws].sum(axis=1))

    def interval(values: np.ndarray) -> dict:
        finite = values[np.isfinite(values)]
        bounds = np.quantile(finite, [0.025, 0.975]).tolist() if len(finite) else [None, None]
        return {'lower': bounds[0], 'upper': bounds[1], 'valid_resamples': len(finite)}

    return {'method': 'paired_nonoverlapping_wall_clock_block_percentile',
            'seed': SEED, 'resamples': RESAMPLES, 'block_us': BOOTSTRAP_US,
            'blocks': nblocks, 'occupied_blocks': int(np.count_nonzero(sums[:, 0])),
            'signed_target_mean_ci95': interval(means), 'correlation_ci95': interval(correlations)}


def summarize(series: CausalSeries) -> dict:
    x = touch_imbalance(series.bid_qty, series.ask_qty)
    feature_ok = ~series.missing & np.isfinite(series.mid) & np.isfinite(x)
    rows = []
    for block in range(3):
        start, end = block * BLOCK_US, (block + 1) * BLOCK_US
        in_block = (series.time_us >= max(start, TRAIN_START_US)) & (series.time_us < end)
        for horizon in HORIZONS_US:
            y, flags = asof_targets(series, horizon, end)
            valid = in_block & feature_ok & np.isfinite(y)
            xv, yv = x[valid], y[valid]
            n = len(xv)
            xc, yc = (xv - xv.mean(), yv - yv.mean()) if n else (xv, yv)
            sums = np.array([n, xc.sum(), yc.sum(), (xc*xc).sum(), (yc*yc).sum(),
                             (xc*yc).sum(), (np.sign(xv)*yv).sum()])
            signed, corr = _metrics_from_sums(sums)
            rows.append({'block': block + 1, 'start_us': max(start, TRAIN_START_US), 'end_us': end,
                         'horizon_us': horizon, 'grid_count': int(in_block.sum()), 'sample_count': n,
                         'missing_feature_count': int((in_block & ~feature_ok).sum()),
                         **{key + '_count': int((in_block & val).sum()) for key, val in flags.items()},
                         'zero_imbalance_count': int((xv == 0).sum()),
                         'positive_imbalance_count': int((xv > 0).sum()),
                         'negative_imbalance_count': int((xv < 0).sum()),
                         'signed_target_mean': float(signed) if np.isfinite(signed) else None,
                         'correlation': float(corr) if np.isfinite(corr) else None,
                         'target_mean': float(yv.mean()) if n else None,
                         'zero_predictor': {'signed_target_mean': 0.0 if n else None,
                                            'mse': float(np.mean(yv*yv)) if n else None,
                                            'correlation': None,
                                            'correlation_reason': 'constant predictor has zero variance'},
                         'bootstrap': block_bootstrap(series.time_us[valid], xv, yv, start, end)})
    return {'schema_version': 1, 'experiment': 'r1-20261107-121500z-s09', 'dataset': DATASET,
            'dataset_identity_status': 'expected contract identity; requires upstream D02 provenance',
            'split': 'train', 'interval_us': [TRAIN_START_US, TRAIN_END_US],
            'target': 'asof_mid(t+h)-mid(t), ticks; purge t+h >= block end',
            'signed_target': 'sign(touch_imbalance)*target; sign(0)=0',
            'rows': rows, 'claim': 'descriptive signal analysis only; no trading or PnL claim'}


def _integer_column(values: np.ndarray, name: str) -> np.ndarray:
    # Reject fractional timestamps instead of truncating them during dtype conversion.
    try:
        parsed = np.asarray(values, dtype=np.int64)
        if any(str(int(v)) != str(raw).strip() for raw, v in zip(values, parsed, strict=True)):
            raise ValueError('noncanonical integer')
        return parsed
    except (ValueError, TypeError, OverflowError) as exc:
        raise ValueError(f'{name} must contain integer values') from exc


def load_series(path: Path, columns: dict[str, str] | None = None) -> CausalSeries:
    mapping = dict(zip(FIELDS, FIELDS, strict=True))
    if columns:
        if set(columns) - set(FIELDS) or any(not isinstance(v, str) for v in columns.values()):
            raise ValueError('column map keys must be canonical fields and values must be names')
        mapping.update(columns)
    if len(set(mapping.values())) != len(FIELDS):
        raise ValueError('column map must use distinct source fields')
    if path.suffix == '.csv':
        with path.open(newline='') as stream:
            reader = csv.DictReader(stream)
            if not set(mapping.values()) <= set(reader.fieldnames or []):
                raise ValueError(f'required mapped fields: {mapping}')
            data = {field: [] for field in FIELDS}
            for row in reader:
                # Check row time before reading its economic columns; never accept a suffix row.
                t = int(row[mapping['time_us']])
                if not TRAIN_START_US <= t < TRAIN_END_US:
                    raise ValueError('artifact must contain train rows only')
                for field in FIELDS:
                    data[field].append(row[mapping[field]])
    elif path.suffix == '.npz':
        with np.load(path, allow_pickle=False) as archive:
            if not set(mapping.values()) <= set(archive.files):
                raise ValueError(f'required mapped fields: {mapping}')
            # Validate times before loading economic arrays.
            times = _integer_column(archive[mapping['time_us']], 'time_us')
            if np.any((times < TRAIN_START_US) | (times >= TRAIN_END_US)):
                raise ValueError('artifact must contain train rows only')
            data = {field: archive[name] for field, name in mapping.items()}
    else:
        raise ValueError('input must be a causal .csv or .npz, not raw tape or gzip')
    arrays = {field: np.asarray(values) for field, values in data.items()}
    if any(a.ndim != 1 for a in arrays.values()) or len({len(a) for a in arrays.values()}) != 1:
        raise ValueError('all columns must be aligned one-dimensional arrays')
    times = _integer_column(arrays['time_us'], 'time_us')
    source = _integer_column(arrays['source_time_us'], 'source_time_us')
    missing_raw = arrays['missing'].astype(str)
    if not np.isin(missing_raw, ['0', '1', 'False', 'True', 'false', 'true']).all():
        raise ValueError('missing must be 0/1 or a boolean')
    missing = np.isin(missing_raw, ['1', 'True', 'true'])
    if len(times) == 0 or np.any(np.diff(times) != GRID_US):
        raise ValueError('require nonempty ordered contiguous 100ms grid; keep missing rows')
    if np.any((times < TRAIN_START_US) | (times >= TRAIN_END_US)):
        raise ValueError('artifact must contain train rows only')
    if np.any(source > times) or np.any(source < -1) or np.any((source == -1) & ~missing):
        raise ValueError('source_time_us must be causal; -1 allowed only for missing rows')
    return CausalSeries(times, source, *(arrays[f].astype(float) for f in ('mid', 'bid_qty', 'ask_qty')), missing)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--columns-json', type=Path, help='JSON mapping canonical fields to artifact fields')
    args = parser.parse_args()
    columns = json.loads(args.columns_json.read_text()) if args.columns_json else None
    series = load_series(args.input, columns)
    report = summarize(series)
    with args.input.open('rb') as stream:
        input_hash = hashlib.file_digest(stream, 'sha256').hexdigest()
    report['input'] = {'path': str(args.input.resolve()), 'sha256': input_hash,
                       'column_map': columns or dict(zip(FIELDS, FIELDS, strict=True))}
    with args.output.open('x') as stream:
        json.dump(report, stream, indent=2, allow_nan=False)
        stream.write('\n')


if __name__ == '__main__':
    main()
