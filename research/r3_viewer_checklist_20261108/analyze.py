"""Audit two observer runs using saved train-only curves; never replay or tune."""
import csv
import gzip
import hashlib
import json
from pathlib import Path
import sys

from dashboard.analysis import asof, correlation, edges, market_blocks

ROOT = Path(__file__).resolve().parents[2]
ORIGINALS = ('20261108T005753577807Z-54b02ed91e21',
             '20261108T010012657393Z-b7a8413552ad')
DATASET = '1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15'


def read(path):
    return json.loads(path.read_text())


def drawdown(points):
    peak = points[0]
    worst = {'loss': 0, 'peak_us': peak[0], 'trough_us': peak[0], 'recovery_us': None}
    for timestamp, value in points:
        if peak[1] - value > worst['loss']:
            worst = dict(loss=peak[1] - value, peak_us=peak[0],
                         trough_us=timestamp, recovery_us=None)
        if value > peak[1]:
            peak = timestamp, value
    level = dict(points)[worst['peak_us']]
    worst['recovery_us'] = next((t for t, p in points if t > worst['trough_us'] and p >= level), None)
    return worst


def summarize_blocks(rows, seconds):
    values = [r['pnl'] for r in rows]
    best = sorted(rows, key=lambda r: r['pnl'], reverse=True)
    total = sum(values)
    # Fold offsets leave sub-millisecond fragments; compare equal-duration blocks.
    full = [r for r in rows if r['seconds'] >= seconds - .001]
    full_values = [r['pnl'] for r in full]
    return dict(count=len(rows), total=total, losing=sum(v < 0 for v in values),
                full_duration_blocks=len(full),
                top1_share=sum(r['pnl'] for r in best[:1]) / total,
                top5_share=sum(r['pnl'] for r in best[:5]) / total,
                pnl_without_top5=total - sum(r['pnl'] for r in best[:5]),
                corr_mid=correlation([r['ret'] for r in full], full_values)[0],
                corr_abs_mid=correlation([abs(r['ret']) for r in full], full_values)[0],
                corr_flow=correlation([r['flow'] for r in full], full_values)[0],
                worst=sorted(rows, key=lambda r: r['pnl'])[:5], best=best[:5])


def main(parent_id, candidate_id):
    pack = ROOT / 'data/quant/round3-train'
    manifest = read(pack / 'manifest.json')
    assert manifest['window_us'] == [0, 3_600_000_000]
    market = []
    fields = ('mid', 'spread', 'imbalance', 'bid_visible', 'ask_visible',
              'signed_volume', 'volume', 'trades', 'ofi')
    with gzip.open(pack / 'grid_1s.csv.gz', 'rt') as stream:
        for row in csv.DictReader(stream):
            market.append(dict(timestamp_us=round(float(row['t_s']) * 1e6),
                               **{k: float(row[k]) if row[k] else None for k in fields}))
    assert max(p['timestamp_us'] for p in market) < 3_600_000_000
    output = {'dataset': DATASET, 'runs': {}, 'market_pack': {
        'manifest_sha256': hashlib.sha256((pack / 'manifest.json').read_bytes()).hexdigest(),
        'grid_sha256': hashlib.sha256((pack / 'grid_1s.csv.gz').read_bytes()).hexdigest()}}
    all_blocks = {}
    for run_id, original_id in zip((parent_id, candidate_id), ORIGINALS):
        directory = ROOT / 'experiments/runs' / run_id
        request, result = read(directory / 'request.json'), read(directory / 'outcome.json')
        old = ROOT / 'experiments/runs' / original_id
        original = read(old / 'outcome.json')
        assert request['dataset']['id'] == DATASET and not request['final']
        assert manifest['source_file_sha256'] == request['dataset']['original_sha256']
        assert request['evaluation']['protocol'] == 'expanding-walk-forward-v1'
        assert result['status'] == 'completed' and result['completed_folds'] == 5
        assert result['backend'] == 'simulator._engine_native'
        strategy = request['candidate']['strategy']
        assert request['candidate']['source_sha256'][strategy] == read(old / 'request.json')['candidate']['source_sha256'][strategy]
        assert result['metrics']['pnl'] == original['metrics']['pnl']
        rows = {seconds: [] for seconds in (60, 300, 900)}
        diagnostics, terminals, drawdowns = [], [], []
        duration = 0
        for fold in result['folds']:
            number = str(fold['fold'])
            target = directory / 'folds' / number
            assert hashlib.sha256((target / 'pnl.csv').read_bytes()).hexdigest() == original['folds'][int(number)-1]['output_sha256']['pnl.csv']
            with (target / 'pnl.csv').open() as stream:
                points = [(int(r['timestamp_us']), float(r['pnl'])) for r in csv.DictReader(stream)]
            times, pnl = map(list, zip(*points))
            a, b = fold['validation']
            assert 0 <= a < b <= 3_600_000_000
            assert points[0] == (a, 0.0)
            assert pnl[-1] == fold['metrics']['pnl']
            duration += read(target / 'metadata.json')['actual_end_us'] - a
            diagnostics.append(read(target / 'execution.json'))
            m = fold['metrics']
            terminals.append(dict(fold=int(number), pnl=m['pnl'], cash=m['cash'], inventory=m['inventory'],
                                  valuation=m['pnl'] - m['cash'] + m['breach_penalty'],
                                  penalty=m['breach_penalty']))
            drawdowns.append(dict(fold=int(number), **drawdown(points)))
            for seconds in rows:
                for block in market_blocks(market, a, b, seconds):
                    start, end = block['start_us'], block['end_us']
                    value = asof(times, pnl, end, 0) - asof(times, pnl, start, 0)
                    rows[seconds].append(dict(fold=int(number), start_us=start, end_us=end,
                                              seconds=(end-start)/1e6, pnl=value,
                                              ret=block['ret'], flow=block['flow']))
                assert abs(sum(r['pnl'] for r in rows[seconds] if r['fold'] == int(number)) - m['pnl']) < 1e-6
        assert len(diagnostics) == 5
        markouts = {}
        for role in ('maker', 'taker'):
            stats = [d['liquidity_markout_1s'][role] for d in diagnostics]
            lots = sum(s['lots'] for s in stats)
            markouts[role] = dict(lots=lots, ticks=sum(s['lot_sum_tick_lots'] for s in stats)/lots if lots else None,
                                  per_fold_ticks=[s['volume_weighted_ticks'] for s in stats],
                                  unmatured_lots=sum(s['unmatured_lots'] for s in stats),
                                  missing_mid_lots=sum(s['missing_mid_lots'] for s in stats))
        entry = dict(original=original_id, curve_parity=True, metrics=result['metrics'],
                     attribution=request['attribution'], terminals=terminals, drawdowns=drawdowns,
                     observed_seconds=duration/1e6, markouts=markouts,
                     inventory_time_fraction={k: sum(d['inventory_time_ge_us'][k] for d in diagnostics)/duration
                                              for k in ('80', '90', '100')},
                     breach_seconds=result['metrics']['breach_penalty']/10000,
                     liquidity_unobserved_lots=sum(d['liquidity_unobserved_lots'] for d in diagnostics),
                     queue_residence_per_fold=[d['queue_residence'] for d in diagnostics],
                     actions={k: sum(d['actions'].get(k, 0) for d in diagnostics) for k in ('submit', 'cancel', 'modify')},
                     by_type={kind: {key: sum(d['by_order_type'][kind].get(key, 0) for d in diagnostics)
                                     for key in ('orders', 'requested_lots', 'filled_lots')}
                              for kind in ('limit', 'ioc')},
                     blocks={str(s): summarize_blocks(r, s) for s, r in rows.items()})
        output['runs'][run_id] = entry
        all_blocks[run_id] = rows
    output['paired'] = {}
    for seconds in (60, 300, 900):
        left, right = all_blocks[parent_id][seconds], all_blocks[candidate_id][seconds]
        assert [(r['start_us'], r['end_us']) for r in left] == [(r['start_us'], r['end_us']) for r in right]
        assert len(left) == len(right)
        deltas = [b['pnl']-a['pnl'] for a, b in zip(left, right)]
        positive = sum(max(0, d) for d in deltas)
        pairs = [(a, b) for a, b in zip(left, right) if a['seconds'] >= seconds - .001]
        output['paired'][str(seconds)] = dict(pnl_correlation=correlation([a['pnl'] for a, b in pairs], [b['pnl'] for a, b in pairs])[0],
                                              candidate_losing=sum(r['pnl'] < 0 for r in right),
                                              both_losing=sum(a['pnl'] < 0 and b['pnl'] < 0 for a, b in zip(left, right)),
                                              net_gain=sum(deltas), largest_gain=max(deltas),
                                              largest_share_net_gain=max(deltas)/sum(deltas),
                                              largest_share_positive_gain=max(deltas)/positive,
                                              net_gain_without_best=sum(deltas)-max(deltas))
    return output


if __name__ == '__main__':
    # Small known cases cover recovered drawdowns and concentration arithmetic.
    assert drawdown([(0, 0), (1, 10), (2, 4), (3, 11)]) == dict(loss=6, peak_us=1, trough_us=2, recovery_us=3)
    assert asof([0, 2], [0, 10], 1) == 0
    assert edges(1, 121_000_000, 60) == [1, 60_000_000, 120_000_000, 121_000_000]
    assert correlation([1, 2, 3], [3, 2, 1])[0] == -1
    print(json.dumps(main(*sys.argv[1:]), indent=2, allow_nan=False))
