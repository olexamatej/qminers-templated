"""Recompute fee/block diagnostics for the whole frozen cohort and selected markouts."""

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import json
from pathlib import Path
import subprocess
import sys
import time

from diagnostics import ROOT, digest, load, write


def fees_and_blocks(record, output):
    run = record['run']
    target = output / run
    target.mkdir()
    logs = ROOT / 'logs/experiments' / run
    outcome = ROOT / 'experiments/runs' / run / 'outcome.json'
    for key, extra in [('r29', ['--engine-explicit-fee-per-lot', '0']),
                       ('r30', ['--pnl', str(logs / 'pnl.csv')])]:
        script = ROOT / 'experiments' / ('r1-20261107-121500z-' + key) / 'analysis.py'
        subprocess.run([sys.executable, str(script), '--fills', str(logs / 'fills.csv'),
                        '--outcome', str(outcome), '--run-id', run,
                        '--output', str(target / (key + '.json')), *extra], check=True)
    return {'candidate': record['candidate'], 'run': run, 'r29': str(target / 'r29.json'),
            'r30': str(target / 'r30.json')}


def markouts(record, output):
    module = load('r30m', 'stream_diagnostic.py')
    module.synthetic_boundary_check()
    result = module.measure_run(ROOT, record['run'])
    path = output / record['run'] / 'r30m.json'
    write(path, result)
    return {'candidate': record['candidate'], 'run': record['run'], 'r30m': str(path)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--results', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    source = json.loads(args.results.read_text())
    assert source['all_completed']
    records = source['results']
    started = time.monotonic()
    index = {'source_results_sha256': digest(args.results), 'postprocessor_sha256': digest(__file__),
             'fee_and_block_diagnostics': [], 'markouts': [],
             'markout_selection': 'T18,T20,inventory cap100,inventory cap20,current inventory strategy,legacy original',
             'unmeasured_markouts': []}
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for result in pool.map(fees_and_blocks, records, [args.output] * len(records)):
            index['fee_and_block_diagnostics'].append(result)
            print('R29/R30', result['candidate'], flush=True)
    chosen = {'A008', 'A010', 'A013', 'A014', 'A018', 'A025'}
    selected = [record for record in records if record['candidate'].split('-')[-1] in chosen]
    index['unmeasured_markouts'] = [record['candidate'] for record in records if record not in selected]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(markouts, record, args.output) for record in selected]
        for future in as_completed(futures):
            result = future.result()
            index['markouts'].append(result)
            print('R30M', result['candidate'], flush=True)
    index['runtime_seconds'] = time.monotonic() - started
    write(args.output / 'index.json', index)


if __name__ == '__main__':
    main()
