"""Append-only TRAIN diagnostics over the captured D02 artifacts."""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import time

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATASET = "362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940"
START, END = 8661, 7200000000
EDGES = [START, 2400000000, 4800000000, END]
HORIZONS = [100000, 1000000, 5000000]
D02 = Path('/home/dev/.t3/worktrees/qminers-templated/t3-b9b03309/logs/campaign/d02/train-v1')
HASHES = {'grid_100ms.csv': '6dfc53fa56157fb018ef159d8d834c8d484f4e356e90543e4d7668919b0df81b',
          'events.csv.gz': '993464fa3d582e974cd194db91840723c2b724a67a3d05f2abac6ef0000416ec'}


def digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def load(key, filename='analysis.py'):
    name = 'alignment_' + key + '_' + filename.replace('.', '_')
    path = ROOT / 'experiments' / ('r1-20261107-121500z-' + key) / filename
    if key == 'r30m':
        path = ROOT / 'experiments/r1-20261107-125500z-r30m' / filename
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def write(path, value):
    with Path(path).open('x') as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write('\n')


def native(value):
    if isinstance(value, dict):
        return {str(k): native(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [native(v) for v in value]
    if isinstance(value, np.generic):
        return native(value.item())
    if isinstance(value, float) and not np.isfinite(value):
        return None
    return value


def read_grid():
    for name, expected in HASHES.items():
        if digest(D02 / name) != expected:
            raise ValueError('D02 input hash mismatch: ' + name)
    grid = pd.read_csv(D02 / 'grid_100ms.csv')
    assert len(grid) == 71999
    assert grid.timestamp_us.between(START, END, inclusive='left').all()
    assert (grid.source_timestamp_us <= grid.timestamp_us).all()
    assert (np.diff(grid.timestamp_us) == 100000).all()
    return grid


def frame(grid):
    return grid.rename(columns={'timestamp_us': 'time_us', 'source_timestamp_us': 'source_time_us'})


def labels(grid):
    times = grid.timestamp_us.to_numpy()
    mids = grid.mid.to_numpy()
    sources = grid.source_timestamp_us.to_numpy()
    ends = np.asarray(EDGES)[np.searchsorted(EDGES, times, side='right')]
    result = {}
    for horizon in HORIZONS:
        target = times + horizon
        index = np.searchsorted(times, target)
        safe = np.minimum(index, len(times) - 1)
        valid = (index < len(times)) & (times[safe] == target) & (target < ends)
        valid &= np.isfinite(mids) & np.isfinite(mids[safe]) & (sources[safe] < ends)
        result[horizon] = (valid, mids[safe], sources[safe])
    return result


def s10(grid):
    module = load('s10')
    targets = labels(grid)
    rows = []
    for i, row in enumerate(grid.itertuples(index=False)):
        depths = []
        for side in ['bid', 'ask']:
            cumulative = [getattr(row, f'{side}_depth_{k}') for k in range(1, 6)]
            marginal = np.diff([0, *cumulative]).tolist()
            assert min(marginal) >= 0
            depths.append(tuple(marginal))
        future = {h: module.ForwardMove(float(v[1][i] - row.mid), int(v[2][i]))
                  if v[0][i] else None for h, v in targets.items()}
        rows.append(module.GridExample(int(row.timestamp_us), row.bid_qty, row.ask_qty,
                                       depths[0], depths[1], future))
    return module.analyze_grid(rows)


def s12(grid):
    module = load('s12')
    prepared = module.prepare_s12_grid({
        'timestamp_us': grid.timestamp_us, 'mid': grid.mid,
        'mid_source_us': grid.source_timestamp_us, 'mid_missing': grid.mid.isna(),
        'market_market_signed_trade_volume_cumulative': grid.signed_volume_cumulative,
        'market_market_trade_source_us': grid.source_timestamp_us,
        'market_market_trade_missing': np.zeros(len(grid), dtype=bool),
    }, [(f'block-{i + 1}', EDGES[i], EDGES[i + 1]) for i in range(3)])
    rows = []
    flow = prepared['trade_flow_5s_signed_volume']
    for block in np.unique(prepared['block_id']):
        for name, horizon in module.HORIZONS_US:
            valid = (prepared['block_id'] == block) & ~prepared['trade_flow_5s_missing']
            valid &= ~prepared[f'mid_change_{name}_missing']
            target = prepared[f'mid_change_{name}'][valid]
            signal = flow[valid]
            corr = float(np.corrcoef(signal, target)[0, 1]) if len(target) > 1 and np.ptp(signal) and np.ptp(target) else None
            rows.append({'block': block, 'horizon_us': horizon, 'paired_n': int(valid.sum()),
                         'correlation': corr, 'mean_signed_move_ticks': float(np.mean(np.sign(signal) * target)) if len(target) else None})
    return {'rows': rows, 'flow_missing': int(prepared['trade_flow_5s_missing'].sum()),
            'definition': '5s cumulative aggressive signed volume difference; sign(flow) predicts future midpoint change',
            'uncertainty': 'not estimated; descriptive train evidence only'}


def s14(grid):
    module = load('s14')
    data = module.add_forward_targets(module.prepare_features(frame(grid)))
    block = np.searchsorted(EDGES, grid.timestamp_us, side='right') - 1
    ends = np.asarray(EDGES)[block + 1]
    for name, horizon in module.HORIZONS_US.items():
        invalid = (grid.timestamp_us.to_numpy() + horizon >= ends)
        data.loc[invalid, f'target_delta_mid_{name}'] = np.nan
    result = module.summarize_by_block(data, block, expected_blocks=[0, 1, 2])
    return {'rows': native(result.to_dict('records')), 'warmup': 'strictly past 60s; continuous within TRAIN',
            'labels': 'exact grid, purged at every fixed 40min block boundary',
            'uncertainty': 'not estimated; descriptive train evidence only'}


def event_rows():
    with gzip.open(D02 / 'events.csv.gz', 'rt', newline='') as stream:
        yield from csv.DictReader(stream)


def d07(grid):
    module = load('d07')
    impulses = ({'impulse_id': row['sequence'], 'event_time_us': int(row['timestamp_us']),
                 'aggressor_side': row['side'], 'executed_quantity': int(row['matched_quantity'])}
                for row in event_rows() if row['operation'] == 'Insert' and int(row['matched_quantity']) > 0)
    projected = [{'grid_time_us': int(r.timestamp_us), 'source_time_us': int(r.source_timestamp_us),
                  'is_missing': bool(np.isnan(r.mid)), 'mid': None if np.isnan(r.mid) else r.mid}
                 for r in grid.itertuples(index=False)]
    result = module.aggregate_event_study(projected, impulses, block_us=2400000000,
                                          purge_block_boundaries=True)
    result['block_duration_us'] = 2400000000
    result['label_purge'] = 'nominal event+horizon strictly before each 40min block end'
    for cell in result['horizons'].values():
        for weighting in ('event_weighted', 'executed_quantity_weighted'):
            cell[weighting]['n_blocks'] = cell[weighting].pop('n_60s_blocks')
    bulk = ROOT / 'logs/experiment-alignment-20261107'
    bulk.mkdir(parents=True, exist_ok=True)
    path = bulk / f'd07-observations-{time.time_ns()}.jsonl.gz'
    counts = {}
    with gzip.open(path, 'xt') as stream:
        for horizon, cell in result['horizons'].items():
            observations = cell.pop('observations')
            counts[horizon] = len(observations)
            for row in observations:
                stream.write(json.dumps({'horizon': horizon, **row}, allow_nan=False) + '\n')
    result['observation_archive'] = {'path': str(path), 'sha256': digest(path), 'counts': counts}
    result['target_definition'] = 'Aggressive market insert event; signed midpoint markout using 100ms as-of grid, not exact event-time price or strategy fill PnL.'
    return result


def d04_from_run(run_id, output):
    """Join captured source rows to a fresh no-trade native match ledger."""
    module = load('d04')
    run = ROOT / 'experiments/runs' / run_id
    request = json.loads((run / 'request.json').read_text())
    outcome = json.loads((run / 'outcome.json').read_text())
    assert request['dataset']['id'] == DATASET
    assert request['segment'] == dict(name='train', start_us=START, end_us=END) or (
        request['segment']['name'] == 'train' and request['segment']['start_us'] == START and request['segment']['end_us'] == END)
    assert request['final'] is False
    assert request['account_mode'] == 'flat-cold-start-market-history-eof-drain-v1'
    assert outcome['status'] == 'completed' and outcome['exit_code'] == 0
    assert outcome['measured_events'] == 2646627
    assert outcome['metrics']['traded_volume'] == 0
    trades_path = ROOT / 'logs/experiments' / run_id / 'trades.csv'
    assert digest(trades_path) == outcome['output_sha256']['trades.csv']
    assert digest(D02 / 'events.csv.gz') == HASHES['events.csv.gz']
    count = 0
    matched = 0
    with trades_path.open(newline='') as stream:
        trades = iter(csv.DictReader(stream))

        def records():
            nonlocal count, matched
            for row in event_rows():
                matches = []
                for _ in range(int(row['match_count'])):
                    trade = next(trades)
                    assert trade['taker_owner'] == trade['maker_owner'] == 'market'
                    assert trade['timestamp_us'] == row['timestamp_us']
                    assert trade['taker_order_id'] == row['order_id']
                    assert trade['taker_side'] == row['side']
                    matches.append(module.MatchRecord(trade['taker_order_id'], trade['maker_order_id'], int(trade['quantity'])))
                assert sum(m.volume for m in matches) == int(row['matched_quantity'])
                matched += len(matches)
                count += 1
                insert = row['operation'] == 'Insert'
                yield module.CausalEventRecord(int(row['sequence']), int(row['timestamp_us']), row['operation'],
                    row['order_id'], row['side'] if insert else None,
                    int(row['volume']) if insert else None, row['lifespan'] if insert else None, tuple(matches))

        result = module.summarize_causal_events(records(), start_us=START, end_us=END)
        assert next(trades, None) is None
    assert count == 2646627 and matched == 225286
    write(output, {'schema': 'alignment-diagnostic-v1', 'experiment': 'd04', 'status': 'completed',
                   'dataset': DATASET, 'split': 'train', 'interval_us': [START, END],
                   'kind': 'market order lifetime and flow diagnostics; no trading PnL',
                   'run_id': run_id, 'request_sha256': digest(run / 'request.json'),
                   'outcome_sha256': digest(run / 'outcome.json'), 'trades_sha256': digest(trades_path),
                   'events_sha256': HASHES['events.csv.gz'], 'adapter_sha256': digest(__file__),
                   'consumer_sha256': digest(ROOT / 'experiments/r1-20261107-121500z-d04/analysis.py'),
                   'correspondence': {'source_events': count, 'individual_matches': matched,
                                      'all_taker_ids_timestamps_sides_match': True,
                                      'all_event_match_counts_and_quantities_match': True},
                   'result': result})


def s15_events():
    before_bid = before_ask = None
    for row in event_rows():
        bid = int(row['bid']) if row['bid'] else None
        ask = int(row['ask']) if row['ask'] else None
        cancel = row['operation'] == 'Cancel'
        side = row['removed_side'] if cancel else row['side']
        if cancel and not side:
            side = 'B'  # Zero removed volume makes an unmatched cancel a no-op.
        yield {'event_time_us': int(row['timestamp_us']), 'row_index': int(row['sequence']),
               'operation': row['operation'], 'side': side,
               'effective_price': int(row['removed_price']) if row['removed_price'] else None,
               'effective_volume': int(row['removed_quantity']),
               'price': int(row['price']) if row['price'] else None,
               'lifespan': row['lifespan'], 'rested_volume': int(row['insert_resting_quantity']),
               'best_bid_before_price': before_bid, 'best_ask_before_price': before_ask,
               'best_bid_after_price': bid, 'best_ask_after_price': ask}
        before_bid, before_ask = bid, ask


def s15(grid):
    module = load('s15')
    flows = module.aggregate_near_touch_events(s15_events(), grid.timestamp_us.astype(int).tolist())
    targets = labels(grid)
    rows = []
    for i, row in enumerate(frame(grid).to_dict('records')):
        row = native(row)
        for h, (valid, mid, source) in targets.items():
            row[f'forward_mid_{h // 1000}ms'] = float(mid[i]) if valid[i] else None
            row[f'label_source_{h // 1000}ms_us'] = int(source[i]) if valid[i] else None
        rows.append(row)
    output = module.paired_predictive_comparison(rows, flows)
    output['adapter_notes'] = ['Original 16 chronological fit/score subdivisions retained within TRAIN; additional labels purged at common 40min boundaries.',
                               'First pre-event touch is unknown; first event has no resting predecessor, so no canceled touch quantity is fabricated.']
    return output


def s16(grid):
    module = load('s16')
    data = frame(grid)
    data = data.rename(columns={'ofi_cumulative': 'event_ofi_cumulative'})
    times = np.fromiter((int(r['timestamp_us']) for r in event_rows()), dtype=np.int64)
    counts = np.searchsorted(times, grid.timestamp_us, side='right')
    gaps = counts - grid.ofi_valid_transitions.to_numpy()
    invalid = np.zeros(len(grid), dtype=bool)
    invalid[10:] = gaps[10:] != gaps[:-10]
    data.loc[invalid, 'event_ofi_cumulative'] = np.nan
    blocks = []
    for i in range(3):
        local = data[(data.time_us >= EDGES[i]) & (data.time_us < EDGES[i + 1])]
        # A separate bounded block forces label purge without touching feature internals.
        result = module.analyze_grid(local.to_dict('list'))
        blocks.append({'block': i + 1, 'interval_us': EDGES[i:i + 2], 'analysis': result})
    return {'blocks': blocks, 'ofi_gap_rows_masked': int(invalid.sum()),
            'limitations': ['OFI endpoints conservatively masked for missing transitions over 1s; this can drop extra valid pairs.',
                            '60s volatility warmup and median grouping are computed separately per block; groups are descriptive, not deployable causal thresholds.',
                            'The four signals share a validity mask within each cell. S14 uses a different 60s normalized mean-reversion definition.']}


def replay_diagnostics(run_ids, out):
    module = load('r30m', 'stream_diagnostic.py')
    module.synthetic_boundary_check()
    for run in run_ids:
        directory = out / run
        directory.mkdir()
        logs = ROOT / 'logs/experiments' / run
        outcome = ROOT / 'experiments/runs' / run / 'outcome.json'
        for key, extra in [('r29', ['--engine-explicit-fee-per-lot', '0']), ('r30', ['--pnl', str(logs / 'pnl.csv')])]:
            script = ROOT / 'experiments' / ('r1-20261107-121500z-' + key) / 'analysis.py'
            subprocess.run([sys.executable, str(script), '--fills', str(logs / 'fills.csv'),
                            '--outcome', str(outcome), '--run-id', run, '--output', str(directory / (key + '.json')), *extra], check=True)
        write(directory / 'r30m.json', module.measure_run(ROOT, run))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--only', choices=['d04', 'd07', 's10', 's12', 's14', 's15', 's16'])
    parser.add_argument('--runs', nargs='*')
    parser.add_argument('--d04-run')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    if args.d04_run:
        d04_from_run(args.d04_run, args.output / 'd04.json')
        return
    if args.runs:
        replay_diagnostics(args.runs, args.output)
        return
    grid = read_grid()
    for key in ([args.only] if args.only else ['d04', 'd07', 's10', 's12', 's14', 's15', 's16']):
        started = time.monotonic()
        receipt = {'schema': 'alignment-diagnostic-v1', 'experiment': key, 'dataset': DATASET,
                   'split': 'train', 'interval_us': [START, END], 'blocks_us': EDGES,
                   'horizons_us': HORIZONS, 'inputs_sha256': HASHES,
                   'adapter_sha256': digest(__file__), 'kind': 'analytical; no trading PnL',
                   'producer': {'source_commit': '947f1faf80447fb8216b8e6a9e08a472251845bd',
                                'engine': 'historical Python market-only producer, independently FIFO checked',
                                'current_engine_correspondence': 'not established by old artifacts; current source adds optional native loader'},
                   'git_head': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()}
        if key == 'd04':
            receipt.update(status='blocked', reason='D04 requires individual maker/taker match IDs, absent from captured D02 scalar events. Requires a new bounded native TRAIN reconstruction adapter; no guessed maker lifetimes.')
        else:
            try:
                receipt.update(status='completed', result=native(globals()[key](grid)))
                receipt['consumer_sha256'] = digest(ROOT / 'experiments' / ('r1-20261107-121500z-' + key) / 'analysis.py')
            except Exception as error:
                receipt.update(status='failed', error=repr(error))
        receipt['runtime_seconds'] = time.monotonic() - started
        write(args.output / (key + '.json'), receipt)
        print(key, receipt['status'], receipt.get('error', ''), flush=True)


if __name__ == '__main__':
    main()
