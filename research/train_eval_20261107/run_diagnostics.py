"""Apply unchanged fee, continuous-block and fill-markout formulas to either split."""

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
DATASET = '362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940'


def digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def load(key, filename='analysis.py'):
    directory = 'r1-20261107-125500z-r30m' if key == 'r30m' else 'r1-20261107-121500z-' + key
    path = ROOT / 'experiments' / directory / filename
    name = 'split_diagnostic_' + key
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def bounds(split):
    return (8661, 7200000000, [8661, 2400000000, 4800000000, 7200000000], 'train', 2646627) if split == 'train' else (7200000000, 9600000000, [7200000000, 9600000000], 'validation', 882283)


def resolve(run, split):
    start, end, edges, name, rows = bounds(split)
    directory = ROOT / 'experiments/runs' / run
    request = json.loads((directory / 'request.json').read_text())
    outcome = json.loads((directory / 'outcome.json').read_text())
    assert request['id'] == run and request['dataset']['id'] == DATASET
    assert request['final'] is False
    assert request['segment']['name'] == name
    assert (request['segment']['start_us'], request['segment']['end_us']) == (start, end)
    assert request['account_mode'] == 'flat-cold-start-market-history-eof-drain-v1'
    assert outcome['status'] == 'completed' and outcome['exit_code'] == 0
    assert outcome['measured_events'] == rows
    logs = ROOT / 'logs/experiments' / run
    for filename in ['fills.csv', 'pnl.csv']:
        assert digest(logs / filename) == outcome['output_sha256'][filename]
    return request, outcome, logs


def one_run(record, split, output):
    started = time.monotonic()
    run = record['train_run'] if split == 'train' and 'train_run' in record else record['run']
    request, outcome, logs = resolve(run, split)
    start, end, edges, name, rows = bounds(split)
    fees = load('r29')
    fee_result = fees.fee_stress_summary(fees.read_tracker_fills(logs / 'fills.csv'), outcome['metrics']['pnl'], 0)
    assert fee_result['total_filled_lots'] == outcome['metrics']['traded_volume']
    block_module = load('r30')
    block_module.TRAIN_START_US, block_module.TRAIN_END_US = start, end
    block_module.BLOCK_EDGES_US = tuple(edges)
    blocks = block_module.analyze(logs / 'pnl.csv', ROOT / 'experiments/runs' / run / 'outcome.json', logs / 'fills.csv')
    assert abs(sum(block['contribution_pnl'] for block in blocks['blocks']) - outcome['metrics']['pnl']) < 1e-9
    for block in blocks['blocks']:
        block['label'] = f'{split}_{block["index"]}'
    module = load('r30m', 'stream_diagnostic.py')
    module.synthetic_boundary_check()
    # Delta logs include the historical market prefix needed to reconstruct the eval book.
    # Fill eligibility remains restricted by BLOCKS and the validated request segment.
    module.TRAIN_START_US, module.TRAIN_END_US = 8661, end
    module.BLOCKS = tuple(zip(edges, edges[1:]))

    def resolve_markout(_root, _run):
        assert _run == run
        deltas = logs / 'book_deltas.csv'
        assert digest(deltas) == outcome['output_sha256']['book_deltas.csv']
        assert Path(outcome['execution_config']['book_delta_log_path']) == deltas
        assert start <= outcome['actual_end_us'] < end
        return request, outcome, logs / 'fills.csv', deltas, {
            'request_json': digest(ROOT / 'experiments/runs' / run / 'request.json'),
            'outcome_json': digest(ROOT / 'experiments/runs' / run / 'outcome.json'),
            'fills_csv': outcome['output_sha256']['fills.csv'],
            'book_deltas_csv': outcome['output_sha256']['book_deltas.csv']}

    module.resolve_run = resolve_markout
    markout = module.measure_run(ROOT, run)
    # The inherited function reserves three counters; retain only the actual declared blocks.
    markout['fill_ledger']['block_fill_rows'] = markout['fill_ledger']['block_fill_rows'][:len(edges)-1]
    markout['fill_ledger']['block_quantity'] = markout['fill_ledger']['block_quantity'][:len(edges)-1]
    result = {'schema': 'train-eval-diagnostic-v1', 'kind': 'trading-postprocess', 'status': 'completed',
              'candidate': record.get('candidate', request['candidate']['candidate']), 'run': run,
              'dataset': DATASET, 'split': split, 'runner_split_name': name, 'interval_us': [start, end],
              'block_edges_us': edges, 'r29': fee_result, 'r30': blocks, 'r30m': markout,
              'sources_sha256': {'driver': digest(__file__), 'r29': digest(fees.__file__),
                                 'r30': digest(block_module.__file__), 'r30m': digest(module.__file__)},
              'runtime_seconds': time.monotonic() - started}
    path = output / (run + '.json')
    with path.open('x') as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write('\n')
    return {'candidate': result['candidate'], 'run': run, 'status': 'completed', 'path': str(path), 'sha256': digest(path)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--index', required=True, type=Path)
    parser.add_argument('--split', choices=['train', 'eval'], required=True)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    source = json.loads(args.index.read_text())
    records = source['results']
    results = []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(one_run, row, args.split, args.output) for row in records]
        for future in as_completed(futures):
            row = future.result()
            results.append(row)
            print(args.split, row['candidate'], 'completed', flush=True)
    with (args.output / 'index.json').open('x') as stream:
        json.dump({'schema': 'train-eval-diagnostic-index-v1', 'split': args.split,
                   'source_index': str(args.index), 'source_index_sha256': digest(args.index),
                   'all_completed': True, 'results': results}, stream, indent=2)


if __name__ == '__main__':
    main()
