"""Check the conditions under which stock Trend can discard unused trades."""

import tempfile
import unittest
from pathlib import Path

from simulator import simulator
from simulator.main import load_strategy_from_file
from simulator.models import OrderRequest, OrderType, Side
from test_simulator_equivalence import python_engine


ROOT = Path(__file__).resolve().parents[1]
NATIVE = simulator.ExchangeSimulator.__module__ == 'simulator._engine_native'
HEADER = 'Time,Operation,OrderId,Side,Volume,Price,Lifespan\n'
MARKET_ONLY = (HEADER + '0,Insert,b,B,10,100,G\n0,Insert,a,A,10,102,G\n'
               '.001,Insert,t1,B,4,102,F\n.002,Insert,t2,A,3,100,F\n'
               '.003,Cancel,unknown,,,,\n')


@unittest.skipUnless(NATIVE, 'native engine is not built')
class NativeTrendTradeTests(unittest.TestCase):
    def replay(self, module, path, *, pending=False, observe=False, log_dir=None):
        strategy = load_strategy_from_file(ROOT / 'strategies' / 'archive' / 'round1' / 'trend_follower.py')
        strategy._order_in_flight = True
        if pending:
            strategy._current_order_side = Side.BUY
        log = log_dir / 'trades.csv' if log_dir else None
        engine = module.ExchangeSimulator(strategy, module.SimulationConfig(trade_log_path=log))
        if module is simulator:
            self.assertEqual(type(engine._native_callbacks).__name__, 'TrendCallbacks')
            self.assertIs(engine._native_on_top, engine._native_original_on_top)
            self.assertIs(strategy.on_order_book_change, engine._native_public_callback)
        private, requests, observations = [], [], []
        original_private = strategy.on_private_order_update

        def on_private(event):
            private.append((event.model_dump(mode='json'), strategy.now_us()))
            original_private(event)

        strategy.on_private_order_update = on_private
        if pending:
            original_send = strategy.send_order

            def send(request):
                requests.append(request.model_dump(mode='json'))
                return original_send(request)

            strategy.send_order = send
            for price, quantity, order_type in ((100, 2, OrderType.IOC), (102, 1, OrderType.LIMIT)):
                engine.submit_order(OrderRequest(side=Side.SELL, price=price, quantity=quantity,
                                                 order_type=order_type))
        if observe:
            if module is simulator:
                original_top = engine._native_on_top

                def on_top(timestamp, bid, ask, trades):
                    observations.append((timestamp, [trade.model_dump(mode='json') for trade in trades]))
                    original_top(timestamp, bid, ask, trades)

                engine._native_on_top = on_top
            else:
                original_public = strategy.on_order_book_change

                def on_public(snapshot, trades):
                    observations.append((snapshot.timestamp_us,
                                         [trade.model_dump(mode='json') for trade in trades]))
                    original_public(snapshot, trades)

                strategy.on_order_book_change = on_public
        result = engine.run(path)
        book = [(order.order_id, order.side.value, order.price, order.remaining_quantity, order.owner)
                for side in (Side.BUY, Side.SELL) for order in engine.book.iter_levels(side)]
        side = strategy._current_order_side
        return dict(result=result.model_dump(), curve=engine.pnl_curve(result.pnl), book=book,
                    flags=(strategy._order_in_flight, side.value if side else None),
                    private=private, requests=requests, observations=observations,
                    log=log.read_bytes() if log else None)

    def test_unused_market_trades_still_update_book_and_last_price(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'tape.csv'
            path.write_text(MARKET_ONLY)
            reference = self.replay(python_engine(), path)
            actual = self.replay(simulator, path)
            self.assertEqual(actual, reference)
            self.assertEqual(actual['result']['mark_price'], 100)
            self.assertEqual(actual['book'], [('b', 'B', 100, 7, 'market'),
                                              ('a', 'A', 102, 6, 'market')])
            self.assertEqual(actual['flags'], (True, None))

    def test_own_resting_fill_can_make_the_entire_trade_prefix_relevant(self):
        tape = (HEADER + '0,Insert,b,B,1,100,G\n0,Insert,a1,A,1,101,G\n'
                '0,Insert,a2,A,10,103,G\n.006,Insert,t,B,2,102,F\n'
                '.012,Cancel,unknown,,,,\n')
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'tape.csv'
            path.write_text(tape)
            reference = self.replay(python_engine(), path, pending=True)
            actual = self.replay(simulator, path, pending=True)
            self.assertEqual(actual, reference)
            self.assertEqual([(request['side'], request['price'], request['quantity'])
                              for request in actual['requests']], [('B', 103, 1)])
            self.assertEqual(actual['result']['fills'], 3)
            self.assertEqual(actual['result']['inventory'], -1)
            self.assertEqual(actual['flags'], (False, 'B'))
            statuses = [event['status'] for event, _ in actual['private']]
            self.assertIn('partially_filled', statuses)
            self.assertIn('canceled', statuses)

    def test_feed_observer_and_trade_log_keep_market_trade_records(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / 'tape.csv'
            path.write_text(MARKET_ONLY)
            for observe in (True, False):
                with self.subTest(observe=observe):
                    runs = []
                    for index, module in enumerate((python_engine(), simulator)):
                        logs = None
                        if not observe:
                            logs = root / str(index)
                            logs.mkdir()
                        runs.append(self.replay(module, path, observe=observe, log_dir=logs))
                    self.assertEqual(*runs)
                    if observe:
                        trades = [trade for _, batch in runs[0]['observations'] for trade in batch]
                        self.assertEqual([(trade['price'], trade['quantity']) for trade in trades],
                                         [(102, 4), (100, 3)])
                    else:
                        self.assertEqual(len(runs[0]['log'].splitlines()), 3)


if __name__ == '__main__':
    unittest.main()
