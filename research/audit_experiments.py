"""Finite rule/knowledge-base ablations; reused later blocks are exploratory."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from research.train_strategy import replay

OUTPUT = ROOT / 'logs' / 'rules-audit'
CANDIDATE = ROOT / 'research' / 'rules_candidate.py'
TRIALS = [
    ('control', {}),
    ('size_200', dict(LOT_SIZE=200)),
    ('topup_2', dict(MAX_ORDERS=2)),
    ('topup_3', dict(MAX_ORDERS=3)),
    ('topup_2_size_200', dict(MAX_ORDERS=2, LOT_SIZE=200)),
    ('retain_one_tick', dict(HYSTERESIS=1)),
    ('tail_50_half_tick', dict(SKEW_START=50, SKEW=.01)),
    ('tail_50_one_tick', dict(SKEW_START=50, SKEW=.02)),
    ('tail_75_one_tick', dict(SKEW_START=75, SKEW=.04)),
    ('imbalance_half', dict(IMBALANCE=.5)),
    ('imbalance_one', dict(IMBALANCE=1)),
    ('imbalance_two', dict(IMBALANCE=2)),
    ('depth_three_half', dict(IMBALANCE=.5, DEPTH_TICKS=3)),
    ('depth_three_one', dict(IMBALANCE=1, DEPTH_TICKS=3)),
    ('ofi_half', dict(OFI=.5)),
    ('ofi_one', dict(OFI=1)),
]


FOLLOWUP = [
    ('topup_3_size_200', dict(MAX_ORDERS=3, LOT_SIZE=200)),
    ('topup_2_size_200_min_1', dict(MAX_ORDERS=2, LOT_SIZE=200, MIN_TOPUP=1)),
    ('topup_3_size_200_min_1', dict(MAX_ORDERS=3, LOT_SIZE=200, MIN_TOPUP=1)),
    ('topup_2_size_200_tail', dict(MAX_ORDERS=2, LOT_SIZE=200, SKEW_START=50, SKEW=.01)),
]


def run(trial):
    name, parameters = trial
    results = {split: replay(parameters, split, strategy_path=CANDIDATE)[0]
               for split in ('fit', 'selection')}
    score = min(row['pnl_per_second'] for row in results.values())
    if any(row['breach_penalty'] or row['max_abs_inventory'] > 100 for row in results.values()):
        raise AssertionError('Risk breach')
    return dict(name=name, parameters=parameters, score=score, results=results)


def evaluate(output):
    strategy = ROOT / 'strategies' / 'inventory_market_maker.py'
    report = dict(status='Exploratory: later blocks already observed',
                  source_sha256=hashlib.sha256(strategy.read_bytes()).hexdigest(), runs={}, stress={})
    for split in ('fit', 'selection', 'validation', 'test'):
        row, points = replay({}, split, strategy_path=strategy)
        report['runs'][split] = row
        (output / f'{split}-pnl.json').write_text(json.dumps(points) + '\n')
        print(split, json.dumps(row), flush=True)
    for delay in (10, 25, 50):
        report['stress'][str(delay)] = {
            split: replay({}, split, latency=delay, strategy_path=strategy)[0]
            for split in ('validation', 'test')}
    (output / 'evaluation.json').write_text(json.dumps(report, indent=2) + '\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers', type=int, default=4)
    phase = parser.add_mutually_exclusive_group()
    phase.add_argument('--followup', action='store_true')
    phase.add_argument('--evaluate', action='store_true')
    parser.add_argument('--output', type=Path, default=OUTPUT)
    args = parser.parse_args()
    output = args.output
    trials = FOLLOWUP if args.followup else TRIALS
    output.mkdir(parents=True, exist_ok=True)
    if args.workers < 1:
        parser.error('--workers must be positive')
    if (output / 'trials.json').exists() or (output / 'evaluation.json').exists():
        raise SystemExit('Preserve prior runs: select a fresh --output directory')
    if args.evaluate:
        evaluate(output)
        return
    manifest = dict(trials=trials, selection_rule='Maximum minimum PnL/second on original fit/selection windows',
                    evaluation_status='All later blocks already observed; exploratory only',
                    source_sha256=hashlib.sha256(CANDIDATE.read_bytes()).hexdigest())
    (output / 'plan.json').write_text(json.dumps(manifest, indent=2)+'\n')
    rows = []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for row in pool.map(run, trials):
            rows.append(row)
            print(json.dumps(row), flush=True)
    rows.sort(key=lambda row: row['score'], reverse=True)
    (output / 'trials.json').write_text(json.dumps(rows, indent=2)+'\n')


if __name__ == '__main__':
    main()
