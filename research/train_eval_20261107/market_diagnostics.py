"""Frozen TRAIN/EVAL market diagnostics with explicit causal split adapters."""

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import csv
import gzip
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import time

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'research/experiment_alignment_20261107'))
import diagnostics as original
from run_diagnostics import bounds, digest
ORIGINAL_LOAD = original.load

TRAIN_ROOT = Path('/home/dev/.t3/worktrees/qminers-templated/t3-b9b03309/logs/campaign/d02/train-v1')
EVAL_ROOT = ROOT / 'logs/train-eval-20261107/d02-eval'
HORIZONS = [100000, 1000000, 5000000]
DATASET = original.DATASET


def write(path, value):
    with Path(path).open('x') as stream:
        json.dump(original.native(value), stream, indent=2, allow_nan=False)
        stream.write('\n')


class Inputs:
    def __init__(self, split):
        self.split = split
        self.start, self.end, self.edges, self.runner_name, self.rows = bounds(split)
        self.root = TRAIN_ROOT if split == 'train' else EVAL_ROOT
        self.summary = json.loads((self.root / 'summary.json').read_text())
        assert self.summary['dataset'] == DATASET
        assert self.summary['interval_us'] == [self.start, self.end]
        for name in ['grid_100ms.csv', 'events.csv.gz']:
            assert digest(self.root / name) == self.summary['artifacts'][name]['sha256']
        self.grid = pd.read_csv(self.root / 'grid_100ms.csv')
        assert len(self.grid) == (71999 if split == 'train' else 24000)
        assert self.grid.timestamp_us.between(self.start, self.end, inclusive='left').all()
        assert (self.grid.source_timestamp_us <= self.grid.timestamp_us).all()

    def events(self):
        with gzip.open(self.root / 'events.csv.gz', 'rt', newline='') as stream:
            yield from csv.DictReader(stream)

    def module(self, key, filename='analysis.py'):
        if key == 's11':
            ofi = ORIGINAL_LOAD('s11', 'ofi.py')
            sys.modules['ofi'] = ofi
        module = ORIGINAL_LOAD(key, filename)
        for name in ['TRAIN_START_US', 'TRAIN_START']:
            if hasattr(module, name):
                setattr(module, name, self.start)
        for name in ['TRAIN_END_US', 'TRAIN_END']:
            if hasattr(module, name):
                setattr(module, name, self.end)
        if hasattr(module, 'BLOCK_EDGES_US'):
            module.BLOCK_EDGES_US = tuple(self.edges)
        if hasattr(module, 'BLOCK_IDS'):
            module.BLOCK_IDS = tuple(f'{self.split}-40m-{i+1}' for i in range(len(self.edges)-1))
        if hasattr(module, 'BLOCKS'):
            module.BLOCKS = tuple(zip(self.edges, self.edges[1:]))
        return module

    def targets(self):
        times = self.grid.timestamp_us.to_numpy()
        mids = self.grid.mid.to_numpy()
        sources = self.grid.source_timestamp_us.to_numpy()
        ends = np.asarray(self.edges)[np.searchsorted(self.edges, times, side='right')]
        output = {}
        for horizon in HORIZONS:
            target = times + horizon
            index = np.searchsorted(times, target)
            safe = np.minimum(index, len(times)-1)
            valid = (index < len(times)) & (times[safe] == target) & (target < ends)
            valid &= np.isfinite(mids) & np.isfinite(mids[safe]) & (sources[safe] < ends)
            output[horizon] = {'valid': valid, 'mid': mids[safe], 'delta': mids[safe]-mids,
                               'source': sources[safe], 'target': target}
        return output

    def signal_rows(self, signals, mask=None):
        rows = []
        times = self.grid.timestamp_us.to_numpy()
        targets = self.targets()
        for index, (start, end) in enumerate(zip(self.edges, self.edges[1:]), 1):
            for horizon, label in targets.items():
                base = (times >= start) & (times < end) & label['valid']
                if mask is not None:
                    base &= mask
                for name, signal in signals.items():
                    valid = base & np.isfinite(signal)
                    x, y = signal[valid], label['delta'][valid]
                    corr = float(np.corrcoef(x, y)[0, 1]) if len(x) > 1 and np.ptp(x) and np.ptp(y) else None
                    rows.append({'block': index, 'start_us': start, 'end_us': end, 'horizon_us': horizon,
                                 'signal': name, 'paired_n': int(valid.sum()),
                                 'correlation': corr, 'mean_signed_move_ticks': float(np.mean(np.sign(x)*y)) if len(x) else None,
                                 'zero_predictor_mse': float(np.mean(y*y)) if len(x) else None,
                                 'missing_or_purged_n': int(((times >= start) & (times < end)).sum()-valid.sum())})
        return rows


def frame(ctx):
    return ctx.grid.rename(columns={'timestamp_us': 'time_us', 'source_timestamp_us': 'source_time_us'})


def touch(ctx):
    b, a = ctx.grid.bid_qty.to_numpy(), ctx.grid.ask_qty.to_numpy()
    return np.divide(b-a, b+a, out=np.full(len(b), np.nan), where=(b+a)>0)


def event_clock(ctx):
    return np.fromiter((int(row['timestamp_us']) for row in ctx.events()), dtype=np.int64)


def d01(ctx):
    return {'measured_event_rows': ctx.rows, 'grid_rows': len(ctx.grid),
            'first_grid_us': int(ctx.grid.timestamp_us.iloc[0]), 'last_grid_us': int(ctx.grid.timestamp_us.iloc[-1]),
            'manifest_id': DATASET, 'data_origin': 'locked Round1 manifest; no fresh entire-tape hash across TEST',
            'excluded_economic_rows_parsed': ctx.summary['receipt']['excluded_economic_rows_parsed']}


def d02(ctx):
    return ctx.summary


def d03(ctx):
    module = ctx.module('d03')
    times = event_clock(ctx).tolist()
    return {'event_timing': module.event_timing_diagnostics(times),
            'hypothetical_callback_delay': module.hypothetical_callback_delay_summary(times),
            'interpretation': 'market timing only; actual internal activation delay remains5ms, distinct from callback observation'}


def compact_archive(key, result, ctx):
    directory = ROOT / 'logs/train-eval-20261107'
    path = directory / f'{key}-{ctx.split}-{time.time_ns()}.json.gz'
    with gzip.open(path, 'xt') as stream:
        json.dump(result, stream, separators=(',', ':'), allow_nan=False)
    if key == 'd04':
        for side in result['limit_lifetimes'].values():
            survival = side.pop('survival')
            durations = [r['duration_us'] for r in survival]
            side['survival_rows'] = len(survival)
            side['survival_checkpoints'] = []
            for horizon in [0, 5000, 100000, 1000000, 5000000, 60000000]:
                index = np.searchsorted(durations, horizon, side='right')-1
                side['survival_checkpoints'].append({'duration_us': horizon, 'survival_probability': survival[index]['survival_probability'] if index >= 0 else 1.0})
    if key == 'd07':
        for cell in result['horizons'].values():
            observations = cell.pop('observations')
            cell['observation_rows_in_archive'] = len(observations)
            for weighting in ['event_weighted', 'executed_quantity_weighted']:
                cell[weighting]['n_blocks'] = cell[weighting].pop('n_60s_blocks')
    result['full_evidence_archive'] = {'path': str(path), 'sha256': digest(path)}
    return result


def d04(ctx):
    if ctx.split == 'train':
        source = ROOT / 'research/experiment_alignment_20261107/diagnostics-d04-native/d04-summary.json'
        return {'reused_exact_train_evidence': str(source), 'sha256': digest(source),
                'result': json.loads(source.read_text())['result']}
    module = ctx.module('d04')
    source = ROOT / 'logs/train-eval-20261107/eval-prefix-d04.csv.gz'

    def records():
        with gzip.open(source, 'rt', newline='') as stream:
            for row in csv.DictReader(stream):
                insert = row['operation'] == 'Insert'
                yield module.CausalEventRecord(int(row['event_index']), int(row['timestamp_us']), row['operation'],
                    row['order_id'], row['side'] if insert else None, int(row['volume']) if insert else None,
                    row['order_type'] if insert else None,
                    tuple(module.MatchRecord(*match) for match in json.loads(row['matches'])))

    result = module.summarize_causal_events(records(), start_us=ctx.start, end_us=ctx.end)
    assert result['records_in_window'] == ctx.rows
    result['prefix_record_sha256'] = digest(source)
    result['native_correspondence'] = 'All prefix+eval matching edges independently compared against native by D02 producer.'
    return compact_archive('d04', result, ctx)


def d05(ctx):
    module = ctx.module('d05', 'stream_adapter.py')
    states = module.iter_event_states(ctx.root / 'events.csv.gz', start_us=ctx.start, end_us=ctx.end)
    result = module.analyze_event_states(states, ctx.start, ctx.end)
    result['initial_prefix_coverage'] = 'Any interval before first measured event is explicitly unobserved in event-time integrals; 100ms grid starts from reconstructed prefix.'
    return {'event_time': result, 'sampled_grid': module.analyze_grid_states(module.iter_grid_states(ctx.root / 'grid_100ms.csv', end_us=ctx.end), ctx.start, ctx.end)}


def d06(ctx):
    module = ctx.module('d06')
    rename = {'timestamp_us': 'grid_time_us', 'source_timestamp_us': 'source_time_us',
              'ofi_cumulative': 'event_ofi_cum', 'signed_volume_cumulative': 'market_signed_trade_volume_cum'}
    rows = frame(ctx).rename(columns={'time_us': 'grid_time_us', **{k:v for k,v in rename.items() if k != 'timestamp_us'}}).to_dict('records')
    for row in rows:
        row['missingness'] = {name: bool(pd.isna(row[name])) for name in module.FEATURE_FIELDS}
        for name in module.FEATURE_FIELDS:
            if row['missingness'][name]:
                row[name] = None
    return module.analyze_grid(rows)


def d07(ctx):
    module = ctx.module('d07')
    impulses = ({'impulse_id': row['sequence'], 'event_time_us': int(row['timestamp_us']),
                 'aggressor_side': row['side'], 'executed_quantity': int(row['matched_quantity'])}
                for row in ctx.events() if row['operation'] == 'Insert' and int(row['matched_quantity']) > 0)
    grid = [{'grid_time_us': int(row.timestamp_us), 'source_time_us': int(row.source_timestamp_us),
             'is_missing': bool(np.isnan(row.mid)), 'mid': None if np.isnan(row.mid) else row.mid}
            for row in ctx.grid.itertuples(index=False)]
    result = module.aggregate_event_study(grid, impulses, train_start_us=ctx.start, train_end_us=ctx.end,
                                          block_us=2400000000, purge_block_boundaries=True)
    result['block_duration_us'] = 2400000000
    return compact_archive('d07', result, ctx)


def d08(ctx):
    source = ROOT / 'research/train_eval_20261107/existing-cohort-eval.json'
    rows = json.loads(source.read_text())['results']
    facts = []
    for row in rows:
        run = row['train_run'] if ctx.split == 'train' else row['run']
        outcome = json.loads((ROOT / 'experiments/runs' / run / 'outcome.json').read_text())
        facts.append({'candidate': row['candidate'], 'run': run,
                      'cash': outcome['metrics']['cash'], 'inventory': outcome['metrics']['inventory'],
                      'traded_volume': outcome['metrics']['traded_volume'], 'penalty': outcome['metrics']['breach_penalty']})
    command = [sys.executable, '-m', 'unittest', 'discover', '-s', str(ROOT / 'experiments/r1-20261107-121500z-d08'), '-p', 'test_order_core.py']
    check = subprocess.run(command, capture_output=True, text=True)
    assert check.returncode == 0
    return {'technical_command': command, 'exit_code': check.returncode, 'test_output': check.stderr,
            'slice_accounting_facts': facts, 'accounting_reconciliation': 'Per-fill cash/inventory and terminal sweep reconciliation is performed for every candidate by R30M, separately retained.',
            'scope': 'Synthetic lifecycle/races tests plus actual slice accounting facts; no separate fictitious D08 trading strategy.'}


def s09(ctx):
    module = ctx.module('s09')
    signal = touch(ctx)
    rows = ctx.signal_rows({'touch_imbalance': signal})
    for row in rows:
        label = ctx.targets()[row['horizon_us']]
        times = ctx.grid.timestamp_us.to_numpy()
        valid = (times >= row['start_us']) & (times < row['end_us']) & label['valid'] & np.isfinite(signal)
        row['bootstrap'] = module.block_bootstrap(times[valid], signal[valid], label['delta'][valid], row['start_us'], row['end_us'])
    return {'rows': rows, 'feature': '(bid_qty-ask_qty)/(bid_qty+ask_qty)', 'fit': 'none'}


def s10(ctx):
    previous_load = original.load
    original.load = ctx.module
    original.START, original.END, original.EDGES = ctx.start, ctx.end, ctx.edges
    try:
        return original.s10(ctx.grid)
    finally:
        original.load = previous_load


def s11(ctx):
    module = ctx.module('s11', 'consumer.py')
    ofi = sys.modules['ofi']
    times = event_clock(ctx)
    prefix_count = ctx.summary['receipt']['prefix_rows']
    counts = np.searchsorted(times, ctx.grid.timestamp_us, side='right') + prefix_count
    points = [ofi.GridPoint(int(r.timestamp_us), int(r.source_timestamp_us),
              None if np.isnan(r.bid) else int(r.bid), None if np.isnan(r.ask) else int(r.ask),
              int(r.bid_qty), int(r.ask_qty), int(r.ofi_cumulative), int(r.ofi_valid_transitions), int(counts[i]))
              for i,r in enumerate(ctx.grid.itertuples(index=False))]
    # Caller validates the exact measured interval; source clocks may legitimately precede it.
    module.TRAIN_START = 0
    result = module.evaluate(points, ofi_policy=module.D02_POLICY)
    result['split'] = ctx.split
    result['prefix_source_policy'] = 'as-of prefix state allowed; feature backward window must fit inside measured block'
    return result


def s12(ctx):
    module = ctx.module('s12')
    prepared = module.prepare_s12_grid({'timestamp_us': ctx.grid.timestamp_us, 'mid': ctx.grid.mid,
        'mid_source_us': ctx.grid.source_timestamp_us, 'mid_missing': ctx.grid.mid.isna(),
        'market_market_signed_trade_volume_cumulative': ctx.grid.signed_volume_cumulative,
        'market_market_trade_source_us': ctx.grid.source_timestamp_us,
        'market_market_trade_missing': np.zeros(len(ctx.grid), dtype=bool)},
        [(f'{ctx.split}-{i+1}',a,b) for i,(a,b) in enumerate(zip(ctx.edges,ctx.edges[1:]))])
    signal = prepared['trade_flow_5s_signed_volume'].astype(float)
    signal[prepared['trade_flow_5s_missing']] = np.nan
    return {'rows': ctx.signal_rows({'aggressive_signed_volume_5s': signal}), 'fit': 'none'}


def s13(ctx):
    module = ctx.module('s13')
    result = module.analyze_momentum(module.project_d02_grid(ctx.grid))
    result['split']['name'] = ctx.split
    return result


def s14(ctx):
    module = ctx.module('s14')
    prepared = module.prepare_features(frame(ctx), train_start_us=ctx.start, train_end_us=ctx.end)
    return {'rows': ctx.signal_rows({'contrarian_past60s_z': prepared.contrarian_signal.to_numpy()}),
            'fit': 'none; causal rolling mean/std from strictly past60s inside each split',
            'missing_warmup_n': int(prepared.contrarian_signal.isna().sum())}


def flow_samples(ctx):
    module = ctx.module('s15')
    first = ctx.grid.iloc[0]
    before = [int(first.bid) if pd.notna(first.bid) and first.source_timestamp_us < ctx.start else None,
              int(first.ask) if pd.notna(first.ask) and first.source_timestamp_us < ctx.start else None]

    def events():
        for row in ctx.events():
            bid, ask = int(row['bid']) if row['bid'] else None, int(row['ask']) if row['ask'] else None
            cancel = row['operation'] == 'Cancel'
            side = row['removed_side'] if cancel else row['side']
            yield {'event_time_us': int(row['timestamp_us']), 'row_index': int(row['sequence']),
                   'operation': row['operation'], 'side': side or 'B',
                   'effective_price': int(row['removed_price']) if row['removed_price'] else None,
                   'effective_volume': int(row['removed_quantity']), 'price': int(row['price']) if row['price'] else None,
                   'lifespan': row['lifespan'], 'rested_volume': int(row['insert_resting_quantity']),
                   'best_bid_before_price': before[0], 'best_ask_before_price': before[1],
                   'best_bid_after_price': bid, 'best_ask_after_price': ask}
            before[:] = [bid, ask]

    flows = module.aggregate_near_touch_events(events(), ctx.grid.timestamp_us.astype(int).tolist(),
                                              feature_start_us=ctx.start, train_end_us=ctx.end)
    labels = ctx.targets()
    output = {}
    for h, label in labels.items():
        samples = []
        for i, row in enumerate(frame(ctx).to_dict('records')):
            row = original.native(row)
            row[f'forward_mid_{h//1000}ms'] = float(label['mid'][i]) if label['valid'][i] else None
            row[f'label_source_{h//1000}ms_us'] = int(label['source'][i]) if label['valid'][i] else None
            sample, _ = module._sample(row, flows[i], h, ctx.end)
            if sample is not None:
                samples.append(sample)
        output[h] = samples
    return module, output


def s15(ctx):
    train = Inputs('train')
    module, training = flow_samples(train)
    _, measured = (module, training) if ctx.split == 'train' else flow_samples(ctx)
    rows, models = [], []
    for h in HORIZONS:
        fitted = {}
        for augmented in [False, True]:
            matrix = np.asarray([module._design(row, augmented=augmented) for row in training[h]])
            target = np.asarray([row['target'] for row in training[h]])
            coef = np.linalg.lstsq(matrix, target, rcond=None)[0]
            fitted[augmented] = coef
            models.append({'horizon_us': h, 'augmented': augmented, 'coefficients': coef.tolist(), 'training_n': len(target)})
        truth = np.asarray([row['target'] for row in measured[h]])
        errors = {}
        for augmented in [False, True]:
            matrix = np.asarray([module._design(row, augmented=augmented) for row in measured[h]])
            prediction = matrix @ fitted[augmented]
            errors['augmented_mse' if augmented else 'baseline_mse'] = float(np.mean((truth-prediction)**2)) if len(truth) else None
        rows.append({'horizon_us': h, 'paired_n': len(truth), **errors,
                     'paired_delta_mse': errors['baseline_mse']-errors['augmented_mse'] if len(truth) else None})
    return {'rows': rows, 'models': models, 'fit': 'OLS fit exclusively on TRAIN rows with labels purged at40min boundaries; exact frozen coefficients used for EVAL; no eval updating',
            'role': 'in-sample frozen fit measurement' if ctx.split == 'train' else 'fixed-model evaluation',
            'original_expanding_train_protocol': 'Historical expanding16-subdivision results remain in alignment diagnostics; this explicit frozen-fit protocol enables EVAL without fitting on EVAL.'}


def s16(ctx):
    module = ctx.module('s16')
    train = Inputs('train')
    volatility_train = module._trailing_realized_volatility(train.grid.mid.to_numpy())
    threshold = float(np.median(volatility_train[np.isfinite(volatility_train)]))
    volatility = module._trailing_realized_volatility(ctx.grid.mid.to_numpy())
    times = event_clock(ctx)
    counts = np.searchsorted(times, ctx.grid.timestamp_us, side='right') + ctx.summary['receipt']['prefix_rows']
    gaps = counts - ctx.grid.ofi_valid_transitions.to_numpy()
    ofi = module._lagged_difference(ctx.grid.ofi_cumulative.to_numpy(dtype=float),10)
    ofi[10:][gaps[10:] != gaps[:-10]] = np.nan
    momentum = module._lagged_difference(ctx.grid.mid.to_numpy(),10)
    signals = {'touch': touch(ctx), 'ofi_1s': ofi, 'momentum_1s': momentum, 'reversion_1s': -momentum}
    common = np.logical_and.reduce([np.isfinite(x) for x in signals.values()])
    spread = (ctx.grid.ask-ctx.grid.bid).to_numpy()
    rows = []
    for spread_name, spread_mask in [('1',spread==1),('2',spread==2),('3+',spread>=3)]:
        for group, vol_mask in [('low',volatility<=threshold),('high',volatility>threshold)]:
            cells = ctx.signal_rows(signals, common & spread_mask & vol_mask & np.isfinite(volatility))
            for row in cells:
                row.update(spread_group=spread_name,volatility_group=group)
            rows.extend(cells)
    return {'rows': rows, 'frozen_volatility_threshold': threshold, 'fit': 'median trailing60s volatility over TRAIN only; identical threshold used for both splits',
            'warmup': '60s trailing volatility and1s signals warm from measured split only; no future backfill',
            'paired_support': 'all four signals share a validity mask within each horizon/regime cell'}


FUNCTIONS = {name:globals()[name] for name in ['d01','d02','d03','d04','d05','d06','d07','d08','s09','s10','s11','s12','s13','s14','s15','s16']}


def one(key, split, output):
    started = time.monotonic()
    ctx = Inputs(split)
    payload = {'schema':'train-eval-diagnostic-v1','experiment':key,'kind':'technical' if key=='d08' else 'market-analytical',
               'dataset':DATASET,'split':split,'runner_split_name':ctx.runner_name,'interval_us':[ctx.start,ctx.end],
               'block_edges_us':ctx.edges,'horizons_us':HORIZONS,'inputs_sha256':{
                   name:ctx.summary['artifacts'][name]['sha256'] for name in ['grid_100ms.csv','events.csv.gz']},
               'driver_sha256':digest(__file__),'status':'running'}
    try:
        payload.update(status='completed',metrics=FUNCTIONS[key](ctx))
    except Exception as error:
        payload.update(status='failed',error=repr(error))
    payload['runtime_seconds']=time.monotonic()-started
    path=output/(key+'-'+split+'.json')
    write(path,payload)
    print(key,split,payload['status'],payload.get('error',''),flush=True)
    return {'experiment':key,'split':split,'status':payload['status'],'path':str(path),'sha256':digest(path)}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--workers',type=int,default=4)
    parser.add_argument('--only',nargs='*',choices=FUNCTIONS)
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    jobs=[(key,split) for key in (args.only or FUNCTIONS) for split in ['train','eval']]
    results=[]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futures=[pool.submit(one,key,split,args.output) for key,split in jobs]
        for future in as_completed(futures):results.append(future.result())
    write(args.output/'index.json',{'schema':'train-eval-diagnostic-index-v1','all_completed':all(r['status']=='completed' for r in results),'results':results})


if __name__=='__main__':
    main()
