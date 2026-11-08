"""Mechanism scouting on the verified PRIVATE joint6 chain only."""
from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path
import zipfile

import numpy as np

from analyze_scouting import linear, multifactor, read_csv, stats
from private_chain import reconstruct_book, reconstruct_trades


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


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--archive', type=Path, required=True)
    parser.add_argument('--evidence', type=Path, required=True)
    parser.add_argument('--private-evidence', type=Path, required=True)
    args = parser.parse_args()
    path = args.evidence
    raw = json.loads((path / 'public-leaderboard.raw.json').read_text())
    verification = json.loads((args.private_evidence / 'private-chain-verification-v3.json').read_text())
    if not verification['accepted_for_identical_private_curve_analysis']:
        raise ValueError('Private chain was not accepted')
    leader_row = next(row for row in raw if row['teamName'] == 'delfini')
    own_row = next(row for row in raw if row['teamName'] == 'Olexa namichej')
    leader = np.asarray([point['pnl'] for point in leader_row['pnlSeries']], dtype=float)
    own = np.asarray([point['pnl'] for point in own_row['pnlSeries']], dtype=float)
    market = read_csv(path / 'private-grid-25s-v3.csv')
    elapsed = market['elapsed_s']
    if not np.array_equal(elapsed, np.asarray([point['elapsedS'] for point in own_row['pnlSeries']])):
        raise ValueError('Private market and public curve grids differ')
    mid_previous = market['mid'][:-1]
    mid_return = np.diff(market['mid'])
    dl = np.diff(leader)
    do = np.diff(own)
    gap = leader - own
    dg = dl - do
    previous_inventory = market['own_inventory'][:-1]
    exposure_pnl = previous_inventory * mid_return
    flow = (market['aggressive_buy_lots'] - market['aggressive_sell_lots'])[1:]
    own_volume = np.diff(market['own_volume'])
    depth_imbalance = ((market['b20'] - market['a20']) / (market['b20'] + market['a20']))[1:]
    valid = np.isfinite(mid_return)

    models = {
        'delfini_pnl_increment_vs_mid_change': linear(mid_return[valid], dl[valid]),
        'own_joint6_pnl_increment_vs_mid_change': linear(mid_return[valid], do[valid]),
        'gap_increment_vs_mid_change': linear(mid_return[valid], dg[valid]),
        'joint6_pnl_increment_vs_known_inventory_times_mid_change': linear(exposure_pnl[valid], do[valid]),
        'joint6_pnl_increment_vs_known_inventory_times_mid_change_no_intercept': linear(exposure_pnl[valid], do[valid], intercept=False),
    }
    halves = {}
    for name, lo, hi in [('0-6000s', 0, 6000), ('6000-12000s', 6000, 12000)]:
        mask = valid & (elapsed[1:] > lo) & (elapsed[1:] <= hi)
        halves[name] = {
            'delfini_slope': linear(mid_return[mask], dl[mask]),
            'own_joint6_slope': linear(mid_return[mask], do[mask]),
            'gap_slope': linear(mid_return[mask], dg[mask]),
            'joint6_known_inventory_slope': linear(exposure_pnl[mask], do[mask]),
        }
    no_own_trade = valid & (own_volume == 0)
    models['joint6_known_inventory_slope_intervals_without_own_fills'] = linear(
        exposure_pnl[no_own_trade], do[no_own_trade])
    features = np.column_stack((mid_return, flow / 1000.0, depth_imbalance, np.abs(mid_return)))
    factor = multifactor(features[valid], {'delfini_delta': dl[valid], 'own_joint6_delta': do[valid]})

    positive = dg > 0
    negative = dg < 0
    positive_sum = float(dg[positive].sum())
    sorted_positive = np.sort(dg[positive])[::-1]
    concentration = {
        'net_gap_12000s': float(gap[-1]),
        'net_gap_6000s': float(gap[np.searchsorted(elapsed, 6000)]),
        'positive_gap_increment_sum': positive_sum,
        'negative_gap_increment_sum': float(dg[negative].sum()),
        'positive_intervals': int(positive.sum()), 'negative_intervals': int(negative.sum()),
        'top5_positive_share_of_positive_sum': float(sorted_positive[:5].sum() / positive_sum),
        'top10_positive_share_of_positive_sum': float(sorted_positive[:10].sum() / positive_sum),
        'top10_positive_sum_divided_by_net_gap': float(sorted_positive[:10].sum() / gap[-1]),
        'delfini_own_increment_correlation': float(np.corrcoef(dl, do)[0, 1]),
        'gap_increment_correlation_with_joint6_increment': float(np.corrcoef(dg, do)[0, 1]),
    }

    block_rows = []
    for block, start in enumerate(range(0, 12000, 600), 1):
        mask = (elapsed[1:] > start) & (elapsed[1:] <= start + 600)
        lo = int(np.searchsorted(elapsed, start))
        hi = min(int(np.searchsorted(elapsed, start + 600)), len(elapsed) - 1)
        block_rows.append({
            'block': block, 'start_s': start, 'end_s': start + 600,
            'delfini_pnl_change': float(leader[hi] - leader[lo]),
            'joint6_pnl_change': float(own[hi] - own[lo]), 'gap_change': float(gap[hi] - gap[lo]),
            'mid_change_ticks': float(market['mid'][hi] - market['mid'][lo]),
            'aggressive_buy_lots': float(market['aggressive_buy_lots'][1:][mask].sum()),
            'aggressive_sell_lots': float(market['aggressive_sell_lots'][1:][mask].sum()),
            'mean_spread_ticks': float(np.nanmean(market['spread'][1:][mask])),
            'own_volume_lots': float(own_volume[mask].sum()),
            'mean_joint6_inventory': float(np.mean(previous_inventory[mask])),
        })
    with (path / 'private-block-gap-v2.csv').open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(block_rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(block_rows)

    top_indices = list(np.argsort(dg)[-10:][::-1]) + list(np.argsort(dg)[:5])
    episodes = []
    for rank, index in enumerate(top_indices, 1):
        episodes.append({
            'selection_rank': rank, 'direction': 'leader_gain' if dg[index] > 0 else 'leader_loss',
            'end_s': elapsed[index + 1], 'delfini_delta': dl[index], 'joint6_delta': do[index],
            'gap_delta': dg[index], 'mid_previous': mid_previous[index], 'mid': market['mid'][index + 1],
            'mid_change': mid_return[index], 'aggressive_flow': flow[index],
            'spread_end': market['spread'][index + 1], 'buy_lots': market['aggressive_buy_lots'][index + 1],
            'sell_lots': market['aggressive_sell_lots'][index + 1],
            'own_volume': own_volume[index], 'joint6_inventory_previous': previous_inventory[index],
            'market_source_age_ms': market['source_age_ms'][index + 1],
        })
    with (path / 'private-top-gap-episodes-v2.csv').open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(episodes[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(episodes)

    summary = {
        'scope': 'Verified PRIVATE evaluation, same complete 480 intervals; not the public 100-minute tape',
        'identity': {
            'private_result_pnl_matches_public_curve_max_abs': verification['curve_max_absolute_difference'],
            'joint6_source_sha256': verification['source_sha256'],
            'archive_sha256': verification['archive_sha256'],
            'origin_us': verification['evaluator_origin_us'],
            'timestamp_mapping': verification['timestamp_mapping'],
        },
        'market_alignment': {
            'valid_overlap_intervals': int(valid.sum()),
            'invalid_or_one_sided_intervals': int((~valid).sum()),
            'source_age_ms': stats(market['source_age_ms'][1:][valid]),
            'market_owner_book_includes_own_footprint': True,
            'competitor_fills_inventory_or_order_identity_available': False,
        },
        'concentration': concentration,
        'increment_stats': {'delfini': stats(dl), 'joint6': stats(do), 'gap': stats(dg),
                            'mid_change': stats(mid_return[valid])},
        'linear_curve_associations_not_hidden_inventory': models,
        'prefix_halves_descriptive_not_holdout': halves,
        'factor_feature_order': ['mid_change_ticks', 'aggressive_flow_1000_lots',
                                 'depth20_imbalance', 'absolute_mid_change_ticks'],
        'multifactor_descriptive_association': factor,
        'known_inventory_calibration': {
            'inventory': stats(previous_inventory[valid]),
            'no_own_fill_intervals': int(no_own_trade.sum()),
            'warning': 'PnL also includes fill cash and executable markout; simple slope is not an inventory identifier. Competitor footprint differs from this baseline run.',
        },
        'block_file': 'private-block-gap-v2.csv', 'episodes_file': 'private-top-gap-episodes-v2.csv',
        'prior_public_chain_artifacts_quarantined': True,
        'attribution': {'member': 'LufyCZ', 'model': 'kimi', 'reasoning_effort': 'xhigh'},
    }
    (path / 'private-curve-analysis-v2.json').write_text(json.dumps(clean(summary), indent=2, allow_nan=False) + '\n')

    # Independent second pass at 50 ms around the five largest positive gap intervals.
    centers = [int(elapsed[index + 1] * 1_000_000) for index in np.argsort(dg)[-5:][::-1]]
    rank_by_center = {center: rank + 1 for rank, center in enumerate(centers)}
    sample_groups = [np.arange(center - 1_000_000, center + 250_001, 50_000, dtype=np.int64)
                     for center in centers]
    custom_grid = np.unique(np.concatenate(([0], *sample_groups)))
    with zipfile.ZipFile(args.archive) as archive:
        book = reconstruct_book(archive, custom_grid)
        trades = reconstruct_trades(archive, custom_grid, book['origin_us'])
    boundary_path = path / 'private-boundaries-50ms-v3.csv'
    write = book['arrays']
    with boundary_path.open('w', newline='') as handle:
        fields = ('selection_rank', 'gap_end_s', 'elapsed_s', 'source_t_us', 'source_age_ms',
                  'bid', 'ask', 'mid', 'spread', 'bq', 'aq', 'buy_lots', 'sell_lots', 'own_volume')
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator='\n')
        writer.writeheader()
        for position, target in enumerate(custom_grid):
            if target == 0:
                continue
            contiguous = position > 0 and custom_grid[position - 1] == target - 50_000
            center = min(centers, key=lambda center: abs(center - target))
            writer.writerow({
                'selection_rank': rank_by_center[center], 'gap_end_s': center / 1e6,
                'elapsed_s': target / 1e6, 'source_t_us': write['source_t_us'][position],
                'source_age_ms': write['source_age_ms'][position], 'bid': write['bid'][position],
                'ask': write['ask'][position], 'mid': write['mid'][position],
                'spread': write['spread'][position], 'bq': write['bq'][position], 'aq': write['aq'][position],
                'buy_lots': trades['aggressive_buy_lots'][position] if contiguous else '',
                'sell_lots': trades['aggressive_sell_lots'][position] if contiguous else '',
                'own_volume': (trades['own_volume'][position] - trades['own_volume'][position - 1]) if contiguous else '',
            })
    print(json.dumps(clean({'concentration': concentration, 'market_alignment': summary['market_alignment'],
                            'linear_models': models, 'boundary_file': str(boundary_path)}), indent=2))


if __name__ == '__main__':
    main()
