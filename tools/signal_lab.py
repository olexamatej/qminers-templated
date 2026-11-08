"""Screen a predictive feature in seconds, before writing any strategy code.

    uv run python tools/signal_lab.py --feature imbalance --feature ofi_1s
    uv run python tools/signal_lab.py --features-file experiments/<id>/features.py --base imbalance,ofi_1s
    uv run python tools/signal_lab.py --list                      # available columns

Input: the causal per-callback feature pack of Round 3 train (`tools/tape_toolbox.py build`,
default `data/tape_toolbox/round3-train-v1`). A features file defines

    def features(f, e):          # e is optional
        return {'name': array_like_of_len(f)}

where `f` is a pandas DataFrame of the pack's columns (one row per public callback, see
tools/tape_toolbox.md) and `e` the aligned raw events (operation, side, quantity_lots,
price_ticks, time_in_force, order_id; offline-only fields — not visible to a live strategy).

Evaluation, on the shared expanding walk-forward folds of the locked train segment:

* samples every `--grid-ms` (default 100 ms) from the last callback at or before that time;
* decision at t, order arrives at t + 5 ms (`--latency-ms`): labels use the market at
  t + latency — `ret` = mid(t+latency+h) − mid(t+latency); a buy pays ask(t+latency),
  a sell receives bid(t+latency); training samples whose label reaches the validation
  start are purged;
* **IC**: Spearman correlation of feature and `ret` per validation fold, with t across folds;
* **take edge**: per fold, the |feature| threshold (`--quantile`) and the sign are fitted on
  that fold's training data; on validation, cross the spread when |feature| ≥ threshold,
  one trade per horizon (cooldown h), and score ticks/lot after the spread;
* **incremental** (`--base`): fold-wise OLS of `ret` on base features (training only);
  IC of the new feature against the base residual and the change in out-of-sample R²;
* **causality check**: every feature is recomputed on truncated prefixes and must match.

This screens information content after spread and latency. It is not a trading result:
queue position, our own impact, inventory limits and penalties need a strategy run
(`python experiment.py try`). Train only; never reads validation/test.
"""

import argparse
import hashlib
import importlib.util
import inspect
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PACK = ROOT / 'data/tape_toolbox/round3-train-v1'
EVENT_CODES = {'operation': {'Insert': 1, 'Cancel': -1}, 'side': {'B': 1, 'A': -1}, 'time_in_force': {'G': 1, 'F': 2}}


def _cache_dir(pack):
    manifest = json.loads((pack / 'manifest.json').read_text())
    key = hashlib.sha256(json.dumps(manifest['artifacts_sha256'], sort_keys=True).encode()).hexdigest()[:16]
    return manifest, pack / '.cache' / key


def load_pack(pack=DEFAULT_PACK, events=False):
    """Columns as memory-mapped numpy arrays; the first call converts the CSV once."""
    import pandas as pd
    pack = Path(pack)
    manifest, cache = _cache_dir(pack)
    wanted = ['features'] + (['events'] if events else [])
    tables = {}
    for name in wanted:
        directory = cache / name
        if not (directory / 'done').exists():
            directory.mkdir(parents=True, exist_ok=True)
            frame = pd.read_csv(pack / f'{name}.csv.gz')
            for column in frame.columns:
                values = frame[column]
                if name == 'events' and column in EVENT_CODES:
                    values = values.map(EVENT_CODES[column]).fillna(0).astype(np.int8)
                elif values.dtype == object:
                    values = pd.to_numeric(values, errors='coerce')
                np.save(directory / f'{column}.npy', values.to_numpy())
            (directory / 'done').write_text('ok')
        tables[name] = pd.DataFrame({p.stem: np.load(p, mmap_mode='r') for p in sorted(directory.glob('*.npy'))})
    return manifest, tables['features'], tables.get('events')


def folds_for(manifest):
    """The default expanding walk-forward plan of the pack's registered dataset."""
    sys.path.insert(0, str(ROOT))
    from experiment_tools.evaluation import EvaluationSpec, make_plan
    from experiment_tools.store import Store
    dataset = Store(ROOT).dataset(manifest['dataset_id'])
    folds = make_plan(dataset, EvaluationSpec())
    end = max(f.validation[1] for f in folds)
    if manifest['window_us'][1] < end:
        raise ValueError('Feature pack does not cover the walk-forward folds')
    return dataset, folds


def compute_features(f, e, names, module=None):
    result = {}
    for name in names:
        if name not in f.columns:
            raise ValueError(f'Unknown pack column {name!r}; see --list')
        result[name] = np.asarray(f[name], dtype=np.float64)
    if module is not None:
        produced = module.features(f, e) if len(inspect.signature(module.features).parameters) > 1 else module.features(f)
        for name, values in produced.items():
            values = np.asarray(values, dtype=np.float64)
            if values.shape != (len(f),):
                raise ValueError(f'Feature {name!r} has shape {values.shape}, expected ({len(f)},)')
            result[name] = values
    return result


def causality_check(f, e, module, names, cuts=(0.37, 0.71)):
    """Recompute on prefixes: a feature that changes when future rows are removed is not causal."""
    if module is None:
        return {}
    full = compute_features(f, e, [], module)
    problems = {}
    for fraction in cuts:
        n = int(len(f) * fraction)
        prefix_f = f.iloc[:n].reset_index(drop=True)
        prefix_e = e.iloc[:n].reset_index(drop=True) if e is not None else None
        part = compute_features(prefix_f, prefix_e, [], module)
        for name in full:
            a, b = full[name][:n], part[name]
            both = np.isfinite(a) & np.isfinite(b)
            mismatch = (np.isfinite(a) != np.isfinite(b)) | (both & ~np.isclose(a, b, rtol=1e-9, atol=1e-9, equal_nan=True))
            if mismatch.any():
                first = int(np.argmax(mismatch))
                problems.setdefault(name, f'differs on a {fraction:.0%} prefix from row {first} '
                                          f'({int(mismatch.sum())} rows): uses future rows or whole-sample statistics')
    return problems


def _rank(x):
    order = np.argsort(x, kind='mergesort')
    ranks = np.empty(len(x))
    ranks[order] = np.arange(len(x))
    return ranks


def spearman(x, y):
    ok = np.isfinite(x) & np.isfinite(y)
    if ok.sum() < 20 or np.std(x[ok]) == 0 or np.std(y[ok]) == 0:
        return None
    return float(np.corrcoef(_rank(x[ok]), _rank(y[ok]))[0, 1])


class Grid:
    """Causal samples and latency-shifted market labels on a fixed time grid."""

    def __init__(self, f, grid_ms, latency_ms, horizons):
        t = np.asarray(f['timestamp_us'], dtype=np.int64)
        valid = np.asarray(f['valid_book']) > 0
        step = int(grid_ms * 1000)
        times = np.arange(t[0] - t[0] % step + step, t[-1], step, dtype=np.int64)
        rows = np.searchsorted(t, times, side='right') - 1
        keep = (rows >= 0) & valid[np.maximum(rows, 0)]
        self.times, self.rows = times[keep], rows[keep]
        mid, bid, ask = (np.asarray(f[c], dtype=np.float64) for c in ('mid', 'bid', 'ask'))
        entry = np.searchsorted(t, self.times + int(latency_ms * 1000), side='right') - 1
        self.entry_mid, self.entry_bid, self.entry_ask = mid[entry], bid[entry], ask[entry]
        self.labels = {}
        for h in horizons:
            target_time = self.times + int(latency_ms * 1000) + int(h * 1e6)
            target = np.searchsorted(t, target_time, side='right') - 1
            later = np.where(target_time <= t[-1], mid[target], np.nan)
            self.labels[h] = {'ret': later - self.entry_mid, 'buy': later - self.entry_ask,
                              'sell': self.entry_bid - later, 'end_us': target_time}

    def mask(self, interval):
        return (self.times >= interval[0]) & (self.times < interval[1])


def _ols(train_x, train_y):
    x = np.column_stack([np.ones(len(train_x)), train_x])
    coef, *_ = np.linalg.lstsq(x, train_y, rcond=None)
    return coef


def evaluate(features, grid, folds, horizons, quantile, base_names=(), regimes=None):
    report = {}
    sampled = {name: values[grid.rows] for name, values in features.items()}
    for name in features:
        if name in base_names:
            continue
        x = sampled[name]
        per_horizon = {}
        for h in horizons:
            label = grid.labels[h]
            ics, trades, edges_all, fold_rows, incremental = [], [], [], [], []
            for fold in folds:
                validation = grid.mask(fold.validation)
                training = np.zeros(len(grid.times), dtype=bool)
                for lo, hi in fold.training:
                    training |= grid.mask((lo, hi))
                training &= label['end_us'] < fold.validation[0]  # purge labels reaching validation
                ic = spearman(x[validation], label['ret'][validation])
                ics.append(ic)
                train_ic = spearman(x[training], label['ret'][training])
                usable = training & np.isfinite(x)
                threshold = float(np.quantile(np.abs(x[usable]), quantile)) if usable.any() else math.inf
                direction = 1.0 if (train_ic or 0) >= 0 else -1.0
                signal = direction * np.sign(x)
                candidates = np.flatnonzero(validation & np.isfinite(x) & (np.abs(x) >= threshold) & (signal != 0)
                                            & np.isfinite(label['ret']))
                taken, next_free = [], -1
                for index in candidates:
                    if grid.times[index] >= next_free:
                        taken.append(index)
                        next_free = grid.times[index] + int(h * 1e6)
                taken = np.asarray(taken, dtype=np.int64)
                edges = np.where(signal[taken] > 0, label['buy'][taken], label['sell'][taken]) if len(taken) else np.array([])
                edges_all.append(edges)
                row = {'fold': fold.fold, 'ic': ic, 'train_ic': train_ic, 'threshold': threshold,
                       'trades': int(len(edges)), 'edge_ticks': float(edges.mean()) if len(edges) else None}
                if base_names:
                    base_train = np.column_stack([sampled[b][training] for b in base_names])
                    keep = np.isfinite(base_train).all(1) & np.isfinite(label['ret'][training]) & np.isfinite(x[training])
                    if keep.sum() > 50:
                        y_train = label['ret'][training][keep]
                        coef = _ols(base_train[keep], y_train)
                        both = _ols(np.column_stack([base_train[keep], x[training][keep]]), y_train)
                        base_val = np.column_stack([sampled[b][validation] for b in base_names])
                        y_val, x_val = label['ret'][validation], x[validation]
                        ok = np.isfinite(base_val).all(1) & np.isfinite(y_val) & np.isfinite(x_val)
                        residual = y_val[ok] - np.column_stack([np.ones(ok.sum()), base_val[ok]]) @ coef
                        residual_both = y_val[ok] - np.column_stack([np.ones(ok.sum()), base_val[ok], x_val[ok]]) @ both
                        sst = float((y_val[ok] ** 2).sum())
                        row.update(residual_ic=spearman(x_val[ok], residual),
                                   r2_base=1 - float((residual ** 2).sum()) / sst if sst else None,
                                   r2_with=1 - float((residual_both ** 2).sum()) / sst if sst else None)
                        incremental.append(row)
                fold_rows.append(row)
            known = [v for v in ics if v is not None]
            edges = np.concatenate(edges_all) if edges_all else np.array([])
            summary = {'ic_mean': float(np.mean(known)) if known else None,
                       'ic_t': float(np.mean(known) / (np.std(known, ddof=1) / math.sqrt(len(known))))
                       if len(known) > 2 and np.std(known, ddof=1) > 0 else None,
                       'ic_positive_folds': sum(v > 0 for v in known), 'folds': fold_rows,
                       'trades': int(len(edges)), 'edge_ticks': float(edges.mean()) if len(edges) else None,
                       'edge_t': float(edges.mean() / (edges.std(ddof=1) / math.sqrt(len(edges))))
                       if len(edges) > 2 and edges.std(ddof=1) > 0 else None,
                       'hit_rate': float((edges > 0).mean()) if len(edges) else None}
            if incremental:
                residual = [r['residual_ic'] for r in incremental if r.get('residual_ic') is not None]
                gains = [r['r2_with'] - r['r2_base'] for r in incremental if r.get('r2_base') is not None]
                summary.update(residual_ic=float(np.mean(residual)) if residual else None,
                               r2_gain=float(np.mean(gains)) if gains else None)
            per_horizon[f'{h:g}s'] = summary
        report[name] = per_horizon
    return report


def render(report, args, problems, folds):
    horizons = [f'{h:g}s' for h in args.horizons]
    lines = [f"Signal lab · {len(folds)} expanding folds (validation "
             + ', '.join(f'[{f.validation[0] / 1e6:.0f}, {f.validation[1] / 1e6:.0f})' for f in folds)
             + f" s) · grid {args.grid_ms:g} ms · entry +{args.latency_ms:g} ms · take quantile {args.quantile:g}", '']
    if problems:
        lines += ['**CAUSALITY CHECK FAILED** — these numbers are not usable:'] + [f'- `{k}`: {v}' for k, v in problems.items()] + ['']
    header = ['Feature', 'Horizon', 'IC (mean)', 'IC t', 'IC>0 folds', 'Takes', 'Edge ticks/lot', 'Edge t', 'Hit']
    if args.base:
        header += ['Residual IC', 'ΔR² OOS']
    lines += ['| ' + ' | '.join(header) + ' |', '| --- | --- |' + ' ---: |' * (len(header) - 2)]
    fmt = lambda v, d=3: '—' if v is None else f'{v:+.{d}f}'
    for name, per_horizon in report.items():
        for h in horizons:
            s = per_horizon[h]
            cells = [f'`{name}`', h, fmt(s['ic_mean']), fmt(s['ic_t'], 2), f"{s['ic_positive_folds']}/{len(folds)}",
                     str(s['trades']), fmt(s['edge_ticks']), fmt(s['edge_t'], 2),
                     '—' if s['hit_rate'] is None else f"{s['hit_rate']:.0%}"]
            if args.base:
                cells += [fmt(s.get('residual_ic')), fmt(s.get('r2_gain'), 5)]
            lines.append('| ' + ' | '.join(cells) + ' |')
    lines += ['', 'IC = Spearman(feature, mid(t+lat+h) − mid(t+lat)) per validation fold; t across folds. '
              'Edge = ticks/lot after crossing the spread at t+lat, threshold and sign fitted on each fold\'s '
              'training data, one take per horizon. Positive edge with |t| ≥ 2 is worth a strategy test; '
              'it does not include queue position, inventory limits or our own impact.']
    return '\n'.join(lines) + '\n'


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('--pack', type=Path, default=DEFAULT_PACK)
    parser.add_argument('--feature', action='append', default=[], help='Pack column to screen; repeat')
    parser.add_argument('--features-file', type=Path, help='Python file defining features(f[, e]) -> {name: array}')
    parser.add_argument('--base', default='', help='Comma-separated pack/derived features for incremental value')
    parser.add_argument('--horizons', type=float, nargs='+', default=[0.1, 0.5, 1.0, 5.0])
    parser.add_argument('--grid-ms', type=float, default=100.0)
    parser.add_argument('--latency-ms', type=float, default=5.0)
    parser.add_argument('--quantile', type=float, default=0.95, help='Take threshold quantile of |feature| on training')
    parser.add_argument('--no-causality-check', action='store_true')
    parser.add_argument('--list', action='store_true', help='List pack columns and exit')
    parser.add_argument('--json', action='store_true')
    parser.add_argument('--out', type=Path, help='Also write the markdown report here')
    args = parser.parse_args(argv)
    if not (args.pack / 'manifest.json').is_file():
        raise SystemExit(f'No feature pack at {args.pack}; build it: uv run python -m tools.tape_toolbox build '
                         f'--input data/round3.csv.gz --out-dir {args.pack}')
    module = None
    if args.features_file:
        spec = importlib.util.spec_from_file_location('signal_lab_features', args.features_file)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    wants_events = module is not None and len(inspect.signature(module.features).parameters) > 1
    manifest, f, e = load_pack(args.pack, events=wants_events)
    if args.list:
        print('\n'.join(f.columns))
        return 0
    base = [b for b in args.base.split(',') if b]
    if not args.feature and module is None:
        raise SystemExit('Nothing to screen: pass --feature <column> and/or --features-file')
    dataset, folds = folds_for(manifest)
    names = list(dict.fromkeys(args.feature + [b for b in base if b in f.columns]))
    features = compute_features(f, e, names, module)
    missing = [b for b in base if b not in features]
    if missing:
        raise SystemExit(f'Unknown base features: {missing}')
    problems = {} if args.no_causality_check else causality_check(f, e, module, names)
    grid = Grid(f, args.grid_ms, args.latency_ms, args.horizons)
    report = evaluate(features, grid, folds, args.horizons, args.quantile, base)
    text = render(report, args, problems, folds)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text)
    print(json.dumps({'causality_problems': problems, 'report': report}, indent=1, default=float) if args.json else text)
    return 2 if problems else 0


if __name__ == '__main__':
    raise SystemExit(main())
