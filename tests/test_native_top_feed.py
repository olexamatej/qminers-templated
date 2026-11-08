"""Exercise the fused feed itself, including its visibility boundary."""

import csv
import tempfile
import unittest
from pathlib import Path

from simulator import simulator
from simulator.models import OrderRequest, OrderType, Side
from simulator.strategy import BaseStrategy
from test_simulator_equivalence import python_engine
from native_fixture import native_strategy


NATIVE = simulator.ExchangeSimulator.__module__ == 'simulator._engine_native'
TAPE = ('Time,Operation,OrderId,Side,Volume,Price,Lifespan\n'
        '0,Insert,b,B,20,100,G\n'
        '0,Insert,a,A,20,110,G\n'
        '.006,Cancel,unknown,,,,\n'
        '.007,Insert,visible,B,10,104,G\n'
        '.008,Cancel,visible,,,,\n'
        '.009,Insert,t1,B,1,108,F\n'
        '.010,Insert,t2,A,1,105,F\n'
        '.020,Insert,t3,B,5,110,F\n'
        '.030,Insert,a2,A,30,111,G\n'
        '.040,Cancel,a,,,,\n'
        '.050,Insert,b2,B,30,109,G\n'
        '.060,Insert,t4,A,10,100,F\n'
        '1.000,Cancel,b,,,,\n'
        '1.010,Cancel,b2,,,,\n'
        '1.020,Cancel,a2,,,,\n')


@unittest.skipUnless(NATIVE, 'native engine is not built')
class NativeTopFeedTests(unittest.TestCase):
    def test_internal_parser_replay_and_errors_match_public_reference(self):
        header = 'Time,Operation,OrderId,Side,Volume,Price,Lifespan\n'
        seed = '0,Insert,seed,B,10,100,G\n'
        cases = (
            '', header, header + seed,
            header + seed + '0.0000005,Insert,a,A,10,102,G\n',
            header + seed + '0.0000015,Cancel,seed,,,,\n',
            header + seed + '0.0000025,Insert,"with\nnewline",A,10,102,G\n',
            header + seed + '0.1,Insert,"with,comma",A,10,102,G\n',
            header + seed + '0.1,Insert,žluťoučký,A,1_000,１０２,G\n',
            header + seed + '0.1,Insert,a,A,10,102,F \n',
            header + seed + '0.1,Cancel,seed,ignored,ignored,ignored,ignored\n',
            header + f'1e30,Insert,b,B,{2**100},{2**100},G\n',
            header + seed + '.1,Insert,a,A,10,102,G\n',
            header + seed + '0.1.2,Cancel,seed,,,,\n',
            header + seed + '.,Cancel,seed,,,,\n',
            header + seed + 'nan,Cancel,seed,,,,\n',
            header + seed + 'inf,Cancel,seed,,,,\n',
            header + seed + '-1,Cancel,seed,,,,\n',
            header + seed + '0.1,Unknown,seed,,,,\n',
            header + seed + '0.1,Insert,a,X,10,102,G\n',
            header + seed + '0.1,Insert,a,A,0,102,G\n',
            header + seed + '0.1,Insert,a,A,10,-1,G\n',
            header + seed + '0.1,Insert,a\n',
            header + seed + '\n',
            'OrderId,Price,Volume,Side,Operation,Time\nb,100,10,B,Insert,0\n',
            header + seed + '0.1,Cancel,seed,,,' + 'x' * (csv.field_size_limit() + 1) + ',\n',
        )

        class Trace(BaseStrategy):
            def __init__(self, shrink_limit):
                super().__init__()
                self.trace = []
                self.shrink_limit = shrink_limit

            def on_order_book_change(self, snapshot, trades):
                self.trace.append((snapshot.model_dump(mode='json'),
                                   [trade.model_dump(mode='json') for trade in trades]))
                if self.shrink_limit:
                    csv.field_size_limit(0)

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'tape.csv'
            limit = csv.field_size_limit()
            for tape in cases:
                for shrink_limit in (False, True):
                    with self.subTest(tape=tape[:160], shrink_limit=shrink_limit):
                        path.write_text(tape)
                        runs = []
                        for module in (python_engine(), simulator):
                            csv.field_size_limit(limit)
                            strategy = Trace(shrink_limit)
                            engine = module.ExchangeSimulator(strategy)
                            try:
                                result = engine.run(path)
                                outcome = result.model_dump(), engine.pnl_curve(result.pnl)
                            except (ValueError, OverflowError, KeyError, IndexError, csv.Error) as error:
                                outcome = type(error), str(error)
                            finally:
                                csv.field_size_limit(limit)
                            runs.append((strategy.trace, outcome))
                        self.assertEqual(*runs)

    def test_fused_quotes_trades_orders_and_private_events_match_full_feed(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'tape.csv'
            path.write_text(TAPE)
            for tier in ('linear', 'quadratic', 'cubic', 'quartic', 'quintic'):
                with self.subTest(tier=tier):
                    runs = []
                    for module in (python_engine(), simulator):
                        strategy = native_strategy(tier)
                        engine = module.ExchangeSimulator(strategy, module.SimulationConfig(
                            public_depth=3, max_position=100, max_potential_position=1000,
                            position_breach_penalty_per_second=10000))
                        trace = []

                        def record(timestamp, bid, ask, trades, live):
                            def quote(order):
                                if order is None:
                                    return None
                                quantity = order.remaining_quantity if live else order.quantity
                                return order.order_id, order.price, quantity
                            trace.append(('top', timestamp, quote(bid), quote(ask),
                                          [trade.model_dump(mode='json') for trade in trades]))

                        def state():
                            trace.append(('state', strategy._inventory, dict(strategy._orders)))

                        if module is simulator:
                            original = engine._native_on_top
                            self.assertIsNotNone(original)

                            def on_top(timestamp, bid, ask, trades):
                                record(timestamp, bid, ask, trades, True)
                                original(timestamp, bid, ask, trades)
                                state()

                            engine._native_on_top = on_top
                        else:
                            original = strategy.on_order_book_change

                            def on_book(snapshot, trades):
                                bid = next((order for order in snapshot.bids if order.owner == 'market'), None)
                                ask = next((order for order in snapshot.asks if order.owner == 'market'), None)
                                record(snapshot.timestamp_us, bid, ask, trades, False)
                                original(snapshot, trades)
                                state()

                            strategy.on_order_book_change = on_book
                        private = strategy.on_private_order_update

                        def on_private(event):
                            trace.append(('private', event.model_dump(mode='json'), strategy.now_us()))
                            private(event)

                        strategy.on_private_order_update = on_private
                        for side, price in ((Side.BUY, 105), (Side.SELL, 108)):
                            engine.submit_order(OrderRequest(side=side, price=price, quantity=1,
                                                             order_type=OrderType.LIMIT))
                        result = engine.run(path)
                        runs.append((trace, result.model_dump(), engine.pnl_curve(result.pnl)))
                    self.assertEqual(*runs)
                    top = [row for row in runs[0][0] if row[0] == 'top']
                    self.assertIsNone(next(row for row in top if row[1] == 6000)[2])
                    self.assertEqual(next(row for row in top if row[1] == 7000)[2][0], 'visible')

    def test_wrapped_callback_and_debug_logging_use_full_snapshots(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'tape.csv'
            path.write_text(TAPE)
            for debug in (False, True):
                strategy = native_strategy()
                log = Path(directory) / 'run.jsonl'
                engine = simulator.ExchangeSimulator(strategy, simulator.SimulationConfig(
                    run_log_path=log if debug else None, min_log_level='DEBUG' if debug else 'INFO'))

                def fail(*args):
                    self.fail('the fused callback must not run')

                engine._native_on_top = fail
                if not debug:
                    original = strategy.on_order_book_change
                    snapshots = []

                    def wrapped(snapshot, trades):
                        snapshots.append(snapshot)
                        original(snapshot, trades)

                    strategy.on_order_book_change = wrapped
                engine.run(path)
                if debug:
                    self.assertIn('"kind":"public_snapshot"', log.read_text())
                else:
                    self.assertEqual(len(snapshots), len(TAPE.splitlines()) - 1)


if __name__ == '__main__':
    unittest.main()
