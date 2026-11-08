"""Align public curves with verified native market and joint6 observations.

Associations describe the public sample; they do not identify a competitor's
orders, fills, inventory or source code. No thresholds or policy are fitted.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path

import numpy as np


def read_csv(path: Path) -> dict[str, np.ndarray]:
    with path.open(newline='') as handle:
        rows = list(csv.DictReader(handle))
    result = {}
    for name in rows[0]:
        result[name] = np.asarray([float(row[name]) if row[name] != '' else np.nan for row in rows])
    return result


def stats(values: np.ndarray) -> dict:
    values = np.asarray(values, dtype=float)
    values = values[np.isfinite(values)]
    if not len(values):
        return {'n': 0}
    return {'n': len(values), 'mean': float(values.mean()),
            'variance_population': float(values.var()),
            'min': float(values.min()), 'median': float(np.median(values)),
            'max': float(values.max()), 'sum': float(values.sum())}


def linear(x: np.ndarray, y: np.ndarray, intercept: bool = True) -> dict:
    good = np.isfinite(x) & np.isfinite(y)
    x = np.asarray(x[good], dtype=float)
    y = np.asarray(y[good], dtype=float)
    if not len(x):
        return {'n': 0, 'intercept': 0.0, 'slope': None, 'rss': 0.0, 'r2': None,
                'residual_mean': None, 'residual_variance': None,
                'residual_rmse': None, 'correlation': None}
    design = np.column_stack((np.ones(len(x)), x)) if intercept else x[:, None]
    beta = np.linalg.lstsq(design, y, rcond=None)[0]
    residual = y - design @ beta
    centered = y - y.mean()
    tss = float(centered @ centered)
    rss = float(residual @ residual)
    slope_index = 1 if intercept else 0
    return {
        'n': len(x), 'intercept': float(beta[0]) if intercept else 0.0,
        'slope': float(beta[slope_index]), 'rss': rss,
        'r2': 1 - rss / tss if tss > 0 else None,
        'residual_mean': float(residual.mean()), 'residual_variance': float(residual.var()),
        'residual_rmse': float(np.sqrt(np.mean(residual ** 2))),
        'correlation': float(np.corrcoef(x, y)[0, 1]) if len(x) > 2 and x.std() > 0 and y.std() > 0 else None,
    }


def multifactor(features: np.ndarray, targets: dict[str, np.ndarray]) -> dict:
    good = np.isfinite(features).all(axis=1)
    for target in targets.values():
        good &= np.isfinite(target)
    x = features[good]
    means = x.mean(axis=0)
    variances = x.var(axis=0)
    standardized = (x - means) / np.sqrt(variances)
    covariance = np.cov(standardized, rowvar=False, bias=True)
    eigenvalues, eigenvectors = np.linalg.eigh(covariance)
    order = np.argsort(eigenvalues)[::-1]
    result = {
        'n': len(x), 'means': means, 'variances': variances,
        'correlation_matrix': np.corrcoef(standardized, rowvar=False),
        'eigenvalues': eigenvalues[order], 'eigenvectors_columns': eigenvectors[:, order],
        'condition_number': float(eigenvalues[order][0] / eigenvalues[order][-1]) if eigenvalues[order][-1] > 0 else None,
        'targets': {},
    }
    for name, target in targets.items():
        y = target[good]
        design = np.column_stack((np.ones(len(x)), standardized))
        beta = np.linalg.lstsq(design, y, rcond=None)[0]
        residual = y - design @ beta
        result['targets'][name] = {
            'standardized_normal_equation_coefficients': beta,
            'residual_sum_squares': float(residual @ residual),
            'r2': float(1 - (residual @ residual) / ((y - y.mean()) @ (y - y.mean()))),
        }
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--evidence', type=Path, required=True)
    parser.add_argument('--scratch', type=Path, required=True)
    args = parser.parse_args()
    path = args.evidence
    raw = json.loads((path / 'public-leaderboard.raw.json').read_text())
    if not isinstance(raw, list) or len(raw) != 59:
        raise ValueError('Unexpected public leaderboard population')
    by_name = {}
    for row in raw:
        if row['teamName'] in by_name:
            raise ValueError('Duplicate team name')
        by_name[row['teamName']] = row
    leader_row = by_name['delfini']
    own_row = by_name['Olexa namichej']
    reference_grid = None
    for row in raw:
        grid = [float(point['elapsedS']) for point in row['pnlSeries']]
        values = [float(point['pnl']) for point in row['pnlSeries']]
        if len(grid) != 481 or len(values) != 481 or any(not math.isfinite(v) for v in grid + values):
            raise ValueError('Incomplete/nonfinite public team curve')
        if any(b < a for a, b in zip(grid, grid[1:])):
            raise ValueError('Nonmonotone public time grid')
        if reference_grid is None:
            reference_grid = grid
        elif grid != reference_grid:
            raise ValueError('Teams do not share the same complete public time grid')
    grid_seconds = np.asarray(reference_grid)
    first_mask = grid_seconds <= 6000.0
    if int(first_mask.sum()) != 241:
        raise ValueError('Expected 240 complete 25-second intervals in the first 100 minutes')
    leader = np.asarray([point['pnl'] for point in leader_row['pnlSeries']], dtype=float)[first_mask]
    own = np.asarray([point['pnl'] for point in own_row['pnlSeries']], dtype=float)[first_mask]

    market = read_csv(path / 'market-25s.csv')
    if not np.array_equal(market['t_s'], np.arange(241) * 25.0):
        raise ValueError('Market/public grid mismatch')
    account = read_csv(path / 'joint6-account-1s.csv')
    if not np.array_equal(account['t_s'], np.arange(6001.0)):
        raise ValueError('Account grid mismatch')
    account25 = {name: values[::25] for name, values in account.items()}
    mid_previous = market['mid'][:-1]
    mid_return = np.diff(market['mid'])
    dl = np.diff(leader)
    do = np.diff(own)
    gap = leader - own
    dg = dl - do
    local_pnl = account25['pnl']
    dlocal = np.diff(local_pnl)
    previous_inventory = account25['inventory'][:-1]
    exposure_pnl = previous_inventory * mid_return
    flow = (market['buy_lots'] - market['sell_lots'])[1:]
    depth_imbalance = ((market['b20'] - market['a20']) / (market['b20'] + market['a20']))[1:]
    valid = np.isfinite(mid_return)
    episode_t = market['t_s'][1:]

    linear_models = {
        'delfini_pnl_increment_vs_mid_change': linear(mid_return[valid], dl[valid]),
        'own_public_pnl_increment_vs_mid_change': linear(mid_return[valid], do[valid]),
        'gap_increment_vs_mid_change': linear(mid_return[valid], dg[valid]),
        'joint6_local_pnl_increment_vs_mid_change': linear(mid_return[valid], dlocal[valid]),
        'joint6_local_pnl_increment_vs_known_inventory_times_mid_change': linear(exposure_pnl[valid], dlocal[valid]),
    }
    halves = {}
    for name, lo, hi in [('0-3000s', 0, 3000), ('3000-6000s', 3000, 6000)]:
        mask = valid & (episode_t > lo) & (episode_t <= hi)
        halves[name] = {
            'delfini_slope': linear(mid_return[mask], dl[mask]),
            'own_public_slope': linear(mid_return[mask], do[mask]),
            'gap_slope': linear(mid_return[mask], dg[mask]),
            'joint6_known_inventory_slope': linear(exposure_pnl[mask], dlocal[mask]),
        }
    feature_names = ['mid_change_ticks', 'aggressive_flow_1000_lots', 'depth20_imbalance', 'absolute_mid_change_ticks']
    features = np.column_stack((mid_return, flow / 1000.0, depth_imbalance, np.abs(mid_return)))
    factor = multifactor(features[valid], {'delfini_delta': dl[valid], 'own_public_delta': do[valid],
                                           'joint6_local_delta': dlocal[valid]})

    positive = dg > 0
    negative = dg < 0
    positive_sum = float(dg[positive].sum())
    negative_sum = float(dg[negative].sum())
    sorted_positive = np.sort(dg[positive])[::-1]
    concentration = {
        'net_gap_6000s': float(gap[-1]), 'positive_gap_increment_sum': positive_sum,
        'negative_gap_increment_sum': negative_sum,
        'positive_intervals': int(positive.sum()), 'negative_intervals': int(negative.sum()),
        'top5_positive_share_of_positive_sum': float(sorted_positive[:5].sum() / positive_sum),
        'top10_positive_share_of_positive_sum': float(sorted_positive[:10].sum() / positive_sum),
        'top10_positive_sum_divided_by_net_gap': float(sorted_positive[:10].sum() / gap[-1]),
        'gap_increment_correlation_with_own_public_increment': float(np.corrcoef(dg, do)[0, 1]),
        'delfini_own_increment_correlation': float(np.corrcoef(dl, do)[0, 1]),
    }

    block_rows = []
    for block, start in enumerate(range(0, 6000, 600), 1):
        mask = (episode_t > start) & (episode_t <= start + 600)
        block_rows.append({
            'block': block, 'start_s': start, 'end_s': start + 600,
            'delfini_pnl_change': float(leader[np.searchsorted(market['t_s'], start + 600)] - leader[np.searchsorted(market['t_s'], start)]),
            'own_public_pnl_change': float(own[np.searchsorted(market['t_s'], start + 600)] - own[np.searchsorted(market['t_s'], start)]),
            'gap_change': float(gap[np.searchsorted(market['t_s'], start + 600)] - gap[np.searchsorted(market['t_s'], start)]),
            'mid_change_ticks': float(market['mid'][np.searchsorted(market['t_s'], start + 600)] - market['mid'][np.searchsorted(market['t_s'], start)]),
            'aggressive_buy_lots': float(market['buy_lots'][1:][mask].sum()),
            'aggressive_sell_lots': float(market['sell_lots'][1:][mask].sum()),
            'mean_spread_ticks': float(np.nanmean(market['spread'][1:][mask])),
            'mean_joint6_inventory': float(np.mean(previous_inventory[mask])),
            'joint6_local_pnl_change': float(local_pnl[np.searchsorted(market['t_s'], start + 600)] - local_pnl[np.searchsorted(market['t_s'], start)]),
        })
    with (path / 'block-gap.csv').open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(block_rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(block_rows)

    top_indices = list(np.argsort(dg)[-10:][::-1]) + list(np.argsort(dg)[:5])
    episode_rows = []
    for rank, index in enumerate(top_indices, 1):
        episode_rows.append({
            'selection_rank': rank, 'direction': 'leader_gain' if dg[index] > 0 else 'leader_loss',
            'end_s': episode_t[index], 'delfini_delta': dl[index], 'own_public_delta': do[index],
            'gap_delta': dg[index], 'joint6_local_delta': dlocal[index],
            'mid_previous': mid_previous[index], 'mid': market['mid'][index + 1], 'mid_change': mid_return[index],
            'aggressive_flow': flow[index], 'spread_end': market['spread'][index + 1],
            'buy_lots': market['buy_lots'][index + 1], 'sell_lots': market['sell_lots'][index + 1],
            'event_count': market['event_count'][index + 1],
            'market_source_age_ms': market['source_age_ms'][index + 1],
            'joint6_inventory_previous': previous_inventory[index],
        })
    with (path / 'top-gap-episodes.csv').open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(episode_rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(episode_rows)

    # Inspect the exact 50 ms boundary cadence around the five largest leader-minus-own gains.
    events = np.load(args.scratch / 'market-events.npy', mmap_mode='r')
    event_t = events[:, 0]
    with (path / 'largest-gap-boundaries-50ms-v2.csv').open('w', newline='') as handle:
        fields = ('selection_rank', 'gap_end_s', 'sample_t_s', 'source_t_us', 'source_age_ms',
                  'bid', 'ask', 'mid', 'spread', 'bq', 'aq', 'buy_lots_since_previous_sample',
                  'sell_lots_since_previous_sample', 'callbacks_since_previous_sample')
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator='\n')
        writer.writeheader()
        for rank, index in enumerate(np.argsort(dg)[-5:][::-1], 1):
            center = int(episode_t[index] * 1_000_000)
            samples = np.arange(center - 1_000_000, center + 250_001, 50_000, dtype=np.int64)
            indices = np.searchsorted(event_t, samples, side='right') - 1
            previous_index = None
            for sample, event_index in zip(samples, indices):
                if event_index < 0:
                    continue
                row = events[event_index]
                writer.writerow({
                    'selection_rank': rank, 'gap_end_s': sample / 1e6,
                    'sample_t_s': sample / 1e6, 'source_t_us': int(row[0]),
                    'source_age_ms': (sample - row[0]) / 1000,
                    'bid': int(row[1]), 'ask': int(row[2]),
                    'mid': (row[1] + row[2]) / 2 if row[1] > 0 and row[2] > row[1] else '',
                    'spread': int(row[2] - row[1]) if row[1] > 0 and row[2] > row[1] else '',
                    'bq': int(row[3]), 'aq': int(row[4]),
                    'buy_lots_since_previous_sample': int(events[previous_index + 1:event_index + 1, 11].sum()) if previous_index is not None and event_index > previous_index else '',
                    'sell_lots_since_previous_sample': int(events[previous_index + 1:event_index + 1, 12].sum()) if previous_index is not None and event_index > previous_index else '',
                    'callbacks_since_previous_sample': int(event_index - previous_index) if previous_index is not None else '',
                })
                previous_index = event_index

    summary = {
        'scope': '0-6000 s only; verified exact public tape; same complete 240 intervals per team',
        'public_population_teams': len(raw),
        'public_curve_points_per_team': len(reference_grid),
        'final_public_only': {
            'delfini_12000s': leader_row['pnl'], 'own_12000s': own_row['pnl'],
            'delfini_6000s': float(leader[-1]), 'own_6000s': float(own[-1]),
            'second_place_team_12000s': sorted(raw, key=lambda row: row['rank'])[1]['teamName'],
            'second_place_pnl_12000s': sorted(raw, key=lambda row: row['rank'])[1]['pnl'],
            'caveat': 'No newly downloaded tape exists for 6000-12000 s; those endpoints are leaderboard observations only.',
        },
        'market_alignment': {
            'valid_overlap_intervals': int(valid.sum()),
            'source_age_ms': stats(market['source_age_ms'][1:][valid]),
            'one_sided_or_missing_mid_intervals': int((~valid).sum()),
            'end_event_range_us': [int(events[0, 0]), int(events[-1, 0])],
        },
        'concentration': concentration,
        'increment_stats': {'delfini': stats(dl), 'own_public': stats(do), 'gap': stats(dg),
                            'joint6_local': stats(dlocal), 'mid_change': stats(mid_return[valid])},
        'linear_models_interpreted_as_curve_associations_not_inventory': linear_models,
        'prefix_halves': halves,
        'factor_feature_order': feature_names,
        'multifactor_descriptive_association': factor,
        'known_inventory_calibration': {
            'actual_joint6_inventory': stats(previous_inventory[valid]),
            'inventory_times_mid_change': stats(exposure_pnl[valid]),
            'warning': 'Even in the known account, executable markout, changing inventory, spread and cash flows prevent interpreting a simple competitor PnL/price slope as hidden signed inventory.',
        },
        'blocks_file': 'block-gap.csv',
        'largest_episodes_file': 'top-gap-episodes.csv',
        'boundary_cadence_file': 'largest-gap-boundaries-50ms-v2.csv',
        'quarantined_diagnostic': 'largest-gap-boundaries-50ms.csv (v1 has invalid first-sample cumulative counters; do not use)',
        'no_competitor_order_identity_claim': True,
    }

    def clean(value):
        if isinstance(value, dict):
            return {key: clean(item) for key, item in value.items()}
        if isinstance(value, (list, tuple)):
            return [clean(item) for item in value]
        if isinstance(value, np.ndarray):
            return clean(value.tolist())
        if isinstance(value, np.generic):
            value = value.item()
        if isinstance(value, float) and not math.isfinite(value):
            return None
        return value

    (path / 'curve-analysis.json').write_text(json.dumps(clean(summary), indent=2, allow_nan=False) + '\n')
    print(json.dumps(clean({'final_public_only': summary['final_public_only'],
                            'concentration': concentration, 'linear_models': linear_models,
                            'market_alignment': summary['market_alignment']}), indent=2))


if __name__ == '__main__':
    main()
