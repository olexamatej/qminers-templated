"""Original 48-candidate experiment against its frozen baseline; holdouts are now observed.

Run from the repository root: .venv/bin/python research/train_strategy.py
Artifacts and prefix replays are written under logs/strategy-research.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
import hashlib
import itertools
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from simulator.main import load_strategy_from_file
from simulator.simulator import ExchangeSimulator, SimulationConfig

# Boundaries fixed before examining held-out prices or strategy returns.
SPLITS = {'fit': (0, 2300), 'selection': (2300, 3450),
          'validation': (3450, 4600), 'test': (4600, 5750)}
ARTIFACTS = ROOT / 'logs' / 'strategy-research'
STRATEGY = ROOT / 'research' / 'baseline_market_maker.py'


def prepare(source):
    """Retain all preceding events so cancellations and resting queues stay valid."""
    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    files = {name: (ARTIFACTS / f'{name}.csv').open('w') for name in SPLITS}
    counts = dict.fromkeys(SPLITS, 0)
    previous = -1
    try:
        with source.open() as stream:
            header = next(stream)
            if header.strip() != 'Time,Operation,OrderId,Side,Volume,Price,Lifespan':
                raise ValueError('Unexpected market data header')
            for file in files.values():
                file.write(header)
            for line in stream:
                timestamp = float(line.split(',', 1)[0])
                if not 0 <= timestamp < 5750 or timestamp < previous:
                    raise ValueError('Expected sorted sample_v2 data in [0, 5750) seconds')
                previous = timestamp
                for name, (_, end) in SPLITS.items():
                    if timestamp < end:
                        files[name].write(line)
                        counts[name] += 1
        if previous < 5700:
            raise ValueError('Dataset does not cover the final holdout')
    finally:
        for file in files.values():
            file.close()
    return {'sha256': hashlib.sha256(source.read_bytes()).hexdigest(), 'events': counts,
            'last_timestamp': previous}


def replay(parameters, split, latency=5, strategy_path=STRATEGY):
    strategy = load_strategy_from_file(strategy_path)
    for name, value in parameters.items():
        setattr(strategy, name, value)
    start, end = SPLITS[split]
    callback = strategy.on_order_book_change

    def on_public(snapshot, trades):
        if snapshot.timestamp_us >= start * 1_000_000:
            callback(snapshot, trades)

    strategy.on_order_book_change = on_public
    engine = ExchangeSimulator(strategy, SimulationConfig(
        max_position=100, max_potential_position=1000,
        position_breach_penalty_per_second=10000, order_accept_delay_ms=latency))
    private = strategy.on_private_order_update
    peak_inventory = 0

    def on_private(event):
        nonlocal peak_inventory
        private(event)
        peak_inventory = max(peak_inventory, abs(engine._inventory))

    strategy.on_private_order_update = on_private
    result = engine.run(ARTIFACTS / f'{split}.csv')
    points = [(t / 1_000_000, pnl) for t, pnl in engine.pnl_curve(result.pnl)
              if t >= start * 1_000_000]
    peak = 0
    drawdown = 0
    for _, pnl in points:
        peak = max(peak, pnl)
        drawdown = max(drawdown, peak - pnl)
    # Non-overlapping five-minute increments; deliberately no IID Sharpe claim.
    blocks = []
    before = 0
    boundary = start + 300
    for timestamp, pnl in points:
        if timestamp >= boundary:
            blocks.append(pnl - before)
            before = pnl
            boundary += 300
    blocks.append(result.pnl - before)
    row = result.model_dump(mode='json')
    # Engine inventory quantiles include the flat prefix; remove that warmup.
    durations = dict(engine._abs_inventory_time_us)
    first_us = engine.pnl_curve(result.pnl)[0][0]
    durations[0] = max(0, durations.get(0, 0) - max(0, start * 1_000_000 - first_us))
    for suffix, quantile in (('50', .5), ('68', .68), ('95', .95), ('997', .997)):
        cumulative = 0
        for inventory, duration in sorted(durations.items()):
            cumulative += duration
            if cumulative >= sum(durations.values()) * quantile:
                row['abs_inventory_q' + suffix] = inventory
                break
    # The simulator's SE includes prefix zeros; omit it for gated windows.
    if start:
        row['pnl_se'] = None
    row.update(max_drawdown=drawdown, max_abs_inventory=peak_inventory,
               pnl_per_second=result.pnl / (end - start),
               block_pnl=blocks, latency_ms=latency)
    return row, points


def candidate(parameters):
    results = {split: replay(parameters, split)[0] for split in ('fit', 'selection')}
    score = min(result['pnl_per_second'] for result in results.values())
    if any(result['breach_penalty'] for result in results.values()):
        score = -1e100
    return {'parameters': parameters, 'score': score, 'results': results}


def tune(workers):
    grid = [dict(LOT_SIZE=lot, SKEW=skew, EDGE=edge, IMPROVE=0)
            for lot, skew, edge in itertools.product((25, 50, 100), (0, .01, .02, .05), (.5, 1, 2))]
    grid += [dict(LOT_SIZE=lot, SKEW=skew, EDGE=.5, IMPROVE=1)
             for lot, skew in itertools.product((25, 50, 100), (0, .01, .02, .05))]
    results = []
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for row in pool.map(candidate, grid):
            results.append(row)
            print(json.dumps(row), flush=True)
    results.sort(key=lambda row: row['score'], reverse=True)
    (ARTIFACTS / 'tuning.json').write_text(json.dumps(results, indent=2) + '\n')
    (ARTIFACTS / 'selected.json').write_text(json.dumps(results[0]['parameters'], indent=2) + '\n')
    return results[0]['parameters']


def evaluate(parameters):
    results = {}
    for split in SPLITS:
        row, points = replay(parameters, split)
        results[split] = row
        (ARTIFACTS / f'{split}-pnl.json').write_text(json.dumps(points) + '\n')
        print(split, json.dumps(row), flush=True)
    results['baseline'] = {split: replay({}, split, strategy_path=ROOT / 'strategies' / 'trend_follower.py')[0]
                           for split in ('validation', 'test')}
    results['untuned_market_maker'] = {
        split: replay(dict(LOT_SIZE=25, SKEW=.02, EDGE=1, IMPROVE=0), split)[0]
        for split in ('validation', 'test')}
    results['latency_stress'] = {str(delay): {split: replay(parameters, split, latency=delay)[0]
                                           for split in ('validation', 'test')}
                                 for delay in (10, 25, 50)}
    results['one_tick_per_unit_cost'] = {
        split: results[split]['pnl'] - results[split]['traded_volume']
        for split in ('validation', 'test')}
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--phase', choices=('prepare', 'tune', 'evaluate', 'all'), default='all')
    parser.add_argument('--data', type=Path, default=ROOT / 'data' / 'sample_v2.csv')
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    if args.workers < 1:
        parser.error('--workers must be positive')
    if args.phase in ('prepare', 'all'):
        metadata = prepare(args.data)
        (ARTIFACTS / 'data.json').write_text(json.dumps(metadata, indent=2) + '\n')
    if args.phase in ('tune', 'all'):
        tune(args.workers)
    if args.phase in ('evaluate', 'all'):
        parameters = json.loads((ARTIFACTS / 'selected.json').read_text())
        results = evaluate(parameters)
        report = {'data': json.loads((ARTIFACTS / 'data.json').read_text()),
                  'splits_seconds': SPLITS, 'parameters': parameters,
                  'engine': ExchangeSimulator.__module__,
                  'source_sha256': {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
                      for name in ('research/baseline_market_maker.py', 'research/train_strategy.py',
                                   'simulator/simulator.py', 'simulator/models.py')},
                  'selection_rule': 'Highest minimum PnL/second across fit and selection; no breach penalties',
                  'candidates': len(json.loads((ARTIFACTS / 'tuning.json').read_text())),
                  'results': results}
        (ARTIFACTS / 'results.json').write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
