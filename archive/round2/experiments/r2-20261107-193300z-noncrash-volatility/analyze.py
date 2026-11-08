"""Descriptive ordinary-volatility comparison over existing market grids and replays."""
import hashlib
import json
from pathlib import Path
import shutil
import sys

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiment_tools.attribution import resolve_attribution
from experiment_tools.runner import environment, git_state

HERE = Path(__file__).resolve().parent


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def save(path, value):
    with path.open('x') as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write('\n')


def bad_periods(mid, step, threshold):
    """Large one-second move, its full interval, and five seconds on either side."""
    lag = round(1 / step)
    jumps = np.flatnonzero(np.abs(mid[lag:] - mid[:-lag]) > threshold) + lag
    delta = np.zeros(len(mid) + 1, dtype=int)
    np.add.at(delta, np.maximum(jumps - lag - round(5 / step), 0), 1)
    np.add.at(delta, np.minimum(jumps + round(5 / step) + 1, len(mid)), -1)
    return ~np.isfinite(mid) | (np.cumsum(delta[:-1]) > 0)


def clear_intervals(bad, left, right):
    """No missing/excluded point anywhere in a measured interval; never stitch gaps."""
    cumulative = np.r_[0, np.cumsum(bad)]
    return (left >= 0) & (right < len(bad)) & (
        cumulative[np.minimum(right + 1, len(bad))] - cumulative[np.maximum(left, 0)] == 0)


def stats(values):
    values = np.asarray(values)
    values = values[np.isfinite(values)]
    if not len(values):
        return {'n': 0}
    return {'n': len(values), 'mean': float(values.mean()), 'sd': float(values.std()),
            'rms': float(np.sqrt(np.mean(values ** 2))), 'mean_abs': float(np.abs(values).mean()),
            'median_abs': float(np.median(np.abs(values))),
            'p90_abs': float(np.quantile(np.abs(values), .9)),
            'p95_abs': float(np.quantile(np.abs(values), .95)),
            'p99_abs': float(np.quantile(np.abs(values), .99))}


def market_grid(round_number):
    folder = ROOT / 'research/market_grid_20261107' / f'round-{round_number}-public-20261107'
    manifest = json.loads((folder / 'manifest.json').read_text())
    assert digest(folder / 'grid_1s.csv') == manifest['grid_sha256']
    frame = pd.read_csv(folder / 'grid_1s.csv')
    assert len(frame) == manifest['points'] and np.all(np.diff(frame.t_s) == 1)
    return frame, manifest


def market_metrics(frame):
    mid = frame.mid.to_numpy()
    t = frame.t_s.to_numpy()
    left, right = np.arange(len(mid) - 1), np.arange(1, len(mid))
    change = np.diff(mid)
    valid = np.isfinite(mid[:-1]) & np.isfinite(mid[1:])
    results = {'raw': stats(change[valid]), 'price_range': [float(np.nanmin(mid)), float(np.nanmax(mid))],
               'mean_spread': float(frame.spread.mean()), 'median_spread': float(frame.spread.median()),
               'mean_touch_lots_per_side': float((frame.bid_q.mean() + frame.ask_q.mean()) / 2)}
    for threshold in (3, 5, 10):
        bad = bad_periods(mid, 1, threshold)
        keep = clear_intervals(bad, left, right) & valid
        energy = change[valid] ** 2
        results[str(threshold)] = {
            'retained_seconds': int(keep.sum()), 'retained_fraction': float(keep.sum() / valid.sum()),
            'ticks': stats(change[keep]), 'bps': stats((mid[1:][keep] / mid[:-1][keep] - 1) * 1e4),
            'large_move_fraction': float(np.mean(np.abs(change[valid]) > threshold)),
            'large_move_squared_change_share': float(energy[np.abs(change[valid]) > threshold].sum() / energy.sum())}
    return results


def weighted_markouts(fills, returns, mask):
    selected = mask & np.isfinite(returns)
    if not selected.any():
        return {'fill_events': 0, 'lots': 0, 'ticks_per_lot': None}
    weights = fills[selected, 3]
    return {'fill_events': int(selected.sum()), 'lots': int(weights.sum()),
            'ticks_per_lot': float(np.average(returns[selected], weights=weights))}


def replay_metrics(name):
    original = Path('/tmp/r2diag') / f'{name}.npz'
    bulk = ROOT / 'logs/noncrash-vol'
    bulk.mkdir(parents=True, exist_ok=True)
    copy = bulk / original.name
    if not copy.exists():
        shutil.copy2(original, copy)
    assert digest(copy) == digest(original)
    arrays = np.load(copy)
    samples, fills, pnl = (arrays[key] for key in ('samples', 'fills', 'pnl'))
    reference = json.loads((ROOT / 'experiments/r2-20261107-183000z-top-three/runs' /
                          f'full-20261107T184256Z-{name}/result.json').read_text())
    assert abs(pnl[-1, 1] - reference['pnl']) < 1e-8
    assert fills[:, 3].sum() == reference['traded_volume']
    assert abs((fills[:, 1] * fills[:, 3]).sum() - reference['inventory']) < 1e-8
    assert abs(-(fills[:, 1] * fills[:, 2] * fills[:, 3]).sum() - reference['cash']) < 1e-8

    def asof(query):
        query = np.asarray(query)
        index = np.searchsorted(samples[:, 0], query, side='right') - 1
        safe = np.maximum(index, 0)
        valid = ((index >= 0) & (query <= 5999996013) &
                 (query - samples[safe, 0] <= 200_000) &
                 (samples[safe, 1] > 0) & (samples[safe, 2] > samples[safe, 1]))
        return np.where(valid, (samples[safe, 1] + samples[safe, 2]) / 2, np.nan)

    times = np.arange(100_000, 6_000_000_000, 100_000)
    mid = asof(times)
    lagged = np.r_[np.full(10, np.nan), mid[:-10]]
    trailing = pd.Series((mid - lagged) ** 2).rolling(300, min_periods=300).mean().pow(.5).to_numpy()
    before = np.searchsorted(times, fills[:, 0], side='left') - 1
    causal_vol = np.where(before >= 0, trailing[np.maximum(before, 0)], np.nan)
    quote = (fills[:, 7] != 8) & (fills[:, 7] != 9)
    take = fills[:, 7] == 8
    align = fills[:, 1] * fills[:, 5]
    left = np.maximum(np.searchsorted(times, fills[:, 0], side='right') - 1, 0)
    modes = {'raw': ~np.isfinite(mid),
             'no_crash_block': ~np.isfinite(mid) | ((times >= 3600e6) & (times < 4200e6))}
    modes.update({f'jump_{threshold}': bad_periods(mid, .1, threshold) for threshold in (3, 5, 10)})
    results = {'source': {'path': str(copy.relative_to(ROOT)), 'sha256': digest(copy),
                         'samples': len(samples), 'fills': len(fills), 'result_reconciled': True},
               'modes': {}, 'volatility_bins': [], 'alignment_bins': []}
    for mode, bad in modes.items():
        cell = {}
        for horizon in (.1, 1, 5, 30):
            future = fills[:, 0] + horizon * 1e6
            right = np.searchsorted(times, future, side='right') - 1
            valid = (future <= times[-1]) & clear_intervals(bad, left, right)
            edge = fills[:, 1] * (asof(future) - fills[:, 2])
            cell[str(horizon)] = {'quote': weighted_markouts(fills, edge, valid & quote),
                                  'take': weighted_markouts(fills, edge, valid & take)}
        results['modes'][mode] = cell
    ordinary = modes['jump_5']
    future = fills[:, 0] + 5e6
    right = np.searchsorted(times, future, side='right') - 1
    valid = (future <= times[-1]) & clear_intervals(ordinary, left, right)
    edge = fills[:, 1] * (asof(future) - fills[:, 2])
    for lo, hi in zip((0, 1.5, 2.5, 3.5, 5, 8), (1.5, 2.5, 3.5, 5, 8, np.inf)):
        mask = valid & (causal_vol >= lo) & (causal_vol < hi)
        results['volatility_bins'].append({'lower': lo, 'upper': hi if np.isfinite(hi) else None,
            'quote_5s': weighted_markouts(fills, edge, mask & quote),
            'take_5s': weighted_markouts(fills, edge, mask & take)})
    for label, mask in (('against', align < -.1), ('neutral', np.abs(align) <= .1), ('supportive', align > .1)):
        results['alignment_bins'].append({'alignment': label,
            'quote_5s': weighted_markouts(fills, edge, valid & quote & mask),
            'take_5s': weighted_markouts(fills, edge, valid & take & mask)})
    one = mid[::10]
    one_t = times[::10] / 1e6
    full = pd.DataFrame({'t_s': one_t, 'mid': one})
    full['spread'] = np.nan
    full['bid_q'] = full['ask_q'] = np.nan
    for threshold in (3, 5, 10):
        bad = bad_periods(mid, .1, threshold)
        right = np.arange(10, len(mid))
        keep = clear_intervals(bad, right - 10, right)
        results[f'full_grid_1s_jump_{threshold}'] = stats((mid[10:] - mid[:-10])[keep])
    starts = pnl[:-1, 0] / 1e6
    deltas = np.diff(pnl[:, 1])
    omit = (starts >= 3600) & (starts < 4200)
    results['continuous_account_pnl_outside_60_70_minutes'] = float(deltas[~omit].sum())
    results['pnl_full'] = reference['pnl']
    results['raw_full_grid_returns_1s'] = stats(mid[10:] - mid[:-10])
    block_rows = []
    for block in range(10):
        mask = (times[10:] >= block * 600e6) & (times[10:] < (block + 1) * 600e6)
        block_rows.append({'minutes': [block * 10, (block + 1) * 10],
                           'raw_1s': stats((mid[10:] - mid[:-10])[mask])})
    results['blocks'] = block_rows
    return results


def main():
    flat = np.zeros(50)
    assert not bad_periods(flat, 1, 5).any()
    jump = np.r_[np.zeros(20), np.full(30, 10.)]
    excluded = bad_periods(jump, 1, 5)
    assert excluded[14:26].all() and not excluded[:14].any() and not excluded[26:].any()
    assert clear_intervals(np.array([False, True, False]), np.array([0]), np.array([2]))[0] == False
    output = HERE / 'results'
    output.mkdir(exist_ok=False)
    round1, manifest1 = market_grid(1)
    round2, manifest2 = market_grid(2)
    market = {'r1_train': market_metrics(round1), 'r1_first_hour': market_metrics(round1[round1.t_s < 3600]),
              'r2_train': market_metrics(round2)}
    replay = {name: replay_metrics(name) for name in ('hb5', 'g')}
    request = {'attribution': resolve_attribution(ROOT).model_dump(), 'git': git_state(ROOT),
               'environment': environment(), 'market_manifests': [manifest1, manifest2],
               'script_sha256': digest(Path(__file__)), 'protocol': 'registered-descriptive-noncrash-volatility-v1',
               'thresholds_ticks': [3, 5, 10], 'buffer_seconds': 5, 'new_backtests': 0}
    save(output / 'request.json', request)
    save(output / 'market.json', market)
    save(output / 'execution.json', replay)
    save(output / 'verification.json', {'manifest_hashes': True, 'uniform_market_grid': True,
         'exclusion_self_checks': True, 'no_returns_across_removed_gaps': True,
         'both_fill_ledgers_reconcile_to_original_results': True, 'new_backtests': 0})
    print(json.dumps({'market': market, 'execution_summary': {k: {
        'pnl_outside_crash': v['continuous_account_pnl_outside_60_70_minutes'],
        'markouts_ordinary': v['modes']['jump_5'], 'vol_bins': v['volatility_bins'],
        'alignment': v['alignment_bins']} for k, v in replay.items()}}, indent=2))


if __name__ == '__main__':
    main()
