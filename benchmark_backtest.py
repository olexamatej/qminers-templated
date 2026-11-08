"""Measure native replay against the Python reference in separate processes."""

import argparse
import json
import os
import statistics
import subprocess
import sys
import time
from pathlib import Path

WORKER = '''
import hashlib, json, sys, time
from pathlib import Path
from simulator.main import load_strategy_from_file
from simulator.models import OrderBookSnapshot, Side
from simulator.simulator import ExchangeSimulator, SimulationConfig
strategy = load_strategy_from_file(sys.argv[1])
engine = ExchangeSimulator(strategy, SimulationConfig(max_position=100, max_potential_position=1000,
                           position_breach_penalty_per_second=10000))
digest = hashlib.sha256()
if sys.argv[3] == 'trace':
    public, private = strategy.on_order_book_change, strategy.on_private_order_update
    def on_public(snapshot, trades):
        digest.update(repr((snapshot.model_dump(mode='json'), [t.model_dump(mode='json') for t in trades])).encode())
        public(snapshot, trades)
    def on_private(event):
        digest.update(repr(event.model_dump(mode='json')).encode())
        private(event)
    if getattr(engine, '_native_on_top', None) is not None:
        top = engine._native_on_top
        def on_top(timestamp, bid, ask, trades):
            snapshot = OrderBookSnapshot(timestamp, list(engine._visible_orders(Side.BUY)),
                                         list(engine._visible_orders(Side.SELL)))
            market_only = engine._native_callbacks.market_only
            if market_only or (not strategy._order_in_flight and trades):
                for live, quotes in ((bid, snapshot.bids), (ask, snapshot.asks)):
                    expected = next((quote for quote in quotes if not market_only or quote.owner == 'market'), None)
                    actual = None if live is None else (live.order_id, live.price, live.remaining_quantity)
                    expected = None if expected is None else (expected.order_id, expected.price, expected.quantity)
                    assert actual == expected, 'Fused top quote differs from full snapshot'
            digest.update(repr((snapshot.model_dump(mode='json'), [t.model_dump(mode='json') for t in trades])).encode())
            top(timestamp, bid, ask, trades)
        engine._native_on_top = on_top
    else:
        strategy.on_order_book_change = on_public
    strategy.on_private_order_update = on_private
start = time.perf_counter()
result = engine.run(Path(sys.argv[2]))
elapsed = time.perf_counter() - start
print(json.dumps(dict(seconds=elapsed, engine=type(engine).__module__, trace=digest.hexdigest(),
                     result=result.model_dump(mode='json'), pnl=engine.pnl_curve(result.pnl),
                     measured_events=engine.measured_events, last_event_us=engine.last_event_us)))
'''


def run(strategy, backtest, python, trace=False):
    environment = dict(os.environ, QMINERS_PYTHON='1' if python else '0')
    start = time.perf_counter()
    process = subprocess.run([sys.executable, '-c', WORKER, str(strategy), str(backtest),
                              'trace' if trace else 'time'], env=environment,
                             cwd=Path(__file__).resolve().parent, text=True, capture_output=True)
    if process.returncode:
        raise RuntimeError(process.stderr.strip())
    row = json.loads(process.stdout)
    row['wall_seconds'] = time.perf_counter() - start
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--strategy', type=Path, default=Path('strategies/archive/round1/trend_follower.py'))
    parser.add_argument('--backtest', type=Path, required=True)
    parser.add_argument('--repeats', type=int, default=3)
    parser.add_argument('--trace', action='store_true', help='Also compare every public and private callback')
    parser.add_argument('--require-speedup', type=float, default=5)
    args = parser.parse_args()
    if args.repeats < 1 or args.require_speedup <= 0:
        parser.error('repeats and required speedup must be positive')
    timings = {'python': [], 'native': []}
    wall_timings = {'python': [], 'native': []}
    expected = None
    for index in range(args.repeats):
        for python in ((True, False) if index % 2 == 0 else (False, True)):
            label = 'python' if python else 'native'
            row = run(args.strategy.resolve(), args.backtest.resolve(), python)
            if not python and row['engine'] != 'simulator._engine_native':
                raise RuntimeError('Native accelerator unavailable or stale; run build_native.py first')
            outcome = row['result'], row['pnl'], row['measured_events'], row['last_event_us']
            if expected is None:
                expected = outcome
            assert outcome == expected, f'{label} changed the result or PnL curve'
            timings[label].append(row['seconds'])
            wall_timings[label].append(row['wall_seconds'])
            print(f'{label}: {row["seconds"]:.3f}s replay, {row["wall_seconds"]:.3f}s total', flush=True)
    if args.trace:
        print('Comparing Python callback trace...', flush=True)
        before = run(args.strategy.resolve(), args.backtest.resolve(), True, True)
        print(f'Python callback trace: {before["trace"]}; comparing native trace...', flush=True)
        after = run(args.strategy.resolve(), args.backtest.resolve(), False, True)
        assert before['trace'] == after['trace'], 'Callback traces differ'
        assert (before['result'], before['pnl'], before['measured_events'], before['last_event_us']) == expected
        assert (after['result'], after['pnl'], after['measured_events'], after['last_event_us']) == expected
        print('Public/private/trade callback traces match', flush=True)
    speedup = statistics.median(wall_timings['python']) / statistics.median(wall_timings['native'])
    replay_speedup = statistics.median(timings['python']) / statistics.median(timings['native'])
    print(json.dumps(dict(timings=timings, wall_timings=wall_timings, speedup=speedup,
                          replay_speedup=replay_speedup, identical_results=True)), flush=True)
    if speedup < args.require_speedup:
        raise SystemExit(f'{speedup:.2f}x is below the required {args.require_speedup:g}x')


if __name__ == '__main__':
    main()
