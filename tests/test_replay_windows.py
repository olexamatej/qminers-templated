import csv
from pathlib import Path
import tempfile
import unittest

from simulator.main import load_strategy_from_file
from simulator.models import OrderRequest, OrderStatus, OrderType, Side
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import BaseStrategy


HEADER = ['Time', 'Operation', 'OrderId', 'Side', 'Volume', 'Price', 'Lifespan']


class BuyOnce(BaseStrategy):
    def __init__(self, quantity=1, order_type=OrderType.IOC, price=None):
        super().__init__()
        self.quantity, self.order_type, self.price = quantity, order_type, price
        self.sent = False
        self.observations = []
        self.updates = []

    def on_order_book_change(self, snapshot, trades):
        self.observations.append((snapshot.timestamp_us, snapshot, list(trades)))
        if not self.sent and snapshot.bids and snapshot.asks:
            self.sent = True
            self.order_id = self.send_order(OrderRequest(side=Side.BUY, quantity=self.quantity,
                price=self.price or snapshot.asks[0].price, order_type=self.order_type))

    def on_private_order_update(self, event):
        self.updates.append(event)


class ReplayWindows(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / 'tape.csv'

    def tape(self, rows):
        with self.path.open('w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(HEADER)
            writer.writerows(rows)
        return self.path

    def engine(self, strategy):
        return ExchangeSimulator(strategy, SimulationConfig(max_position=100, max_potential_position=1000,
            position_breach_penalty_per_second=10000, order_accept_delay_ms=5))

    def window_tape(self, suffix_price=105):
        return self.tape([
            [0, 'Insert', 'bid', 'B', 10, 99, 'G'],
            [.001, 'Insert', 'ask', 'A', 10, 101, 'G'],
            [1, 'Insert', 'bid2', 'B', 10, 98, 'G'],
            [1.1, 'Cancel', 'ask', '', '', '', ''],
            [1.2, 'Insert', 'ask2', 'A', 10, 105, 'G'],
            [2, 'Cancel', 'bid', '', '', '', ''],
            [2.1, 'Insert', 'bid3', 'B', 10, 97, 'G'],
            [3, 'Insert', 'future', 'A', 10, suffix_price, 'G'],
        ])

    def test_cold_start_reconstructs_book_and_clears_past_trades(self):
        strategy = BuyOnce()
        engine = self.engine(strategy)
        result = engine.run(self.window_tape(), start_us=1000000, end_us=3000000)
        self.assertEqual(strategy.observations[0][0], 1000000)
        self.assertEqual(strategy.observations[0][1].bids[0].order_id, 'bid')
        self.assertEqual(strategy.observations[0][2], [])
        self.assertEqual((result.cash, result.inventory, result.pnl), (-101, 1, -3))
        self.assertTrue(all(t < 3000000 for t, _, _ in strategy.observations))
        self.assertEqual(engine.last_event_us, 2100000)

    def test_future_suffix_does_not_affect_window_including_malformed_excluded_row(self):
        one = self.engine(BuyOnce()).run(self.window_tape(105), start_us=1000000, end_us=3000000)
        self.window_tape(1)
        with self.path.open('a') as f:
            f.write('4,Unsupported,broken,,,,\n')
        two = self.engine(BuyOnce()).run(self.path, start_us=1000000, end_us=3000000)
        self.assertEqual(one, two)

    def test_full_window_matches_ordinary_replay_and_endpoint_ties_stay_out(self):
        path = self.window_tape()
        ordinary = self.engine(BuyOnce()).run(path)
        bounded = self.engine(BuyOnce()).run(path, start_us=0, end_us=3000001)
        self.assertEqual(ordinary, bounded)
        with path.open('a') as f:
            f.write('3,Insert,tied,B,2,96,G\n')
        strategy = BuyOnce()
        self.engine(strategy).run(path, start_us=1000000, end_us=3000000)
        self.assertEqual([t for t, _, _ in strategy.observations], [1000000, 1100000, 1200000, 2000000, 2100000])

    def test_partial_ioc_and_terminal_loss(self):
        strategy = BuyOnce(quantity=3)
        result = self.engine(strategy).run(self.tape([
            [0, 'Insert', 'b', 'B', 10, 99, 'G'],
            [.001, 'Insert', 'a', 'A', 2, 101, 'G'],
            [1, 'Insert', 'b2', 'B', 10, 98, 'G']]))
        self.assertEqual((result.cash, result.inventory, result.pnl), (-202, 2, -4))
        statuses = [event.status for event in strategy.updates]
        self.assertIn(OrderStatus.PARTIALLY_FILLED, statuses)
        self.assertIn(OrderStatus.CANCELED, statuses)

    def test_fill_can_beat_a_delayed_cancel(self):
        class CancelRace(BuyOnce):
            def on_order_book_change(self, snapshot, trades):
                super().on_order_book_change(snapshot, trades)
                if snapshot.timestamp_us == 10000:
                    self.cancel_order(self.order_id)
        strategy = CancelRace(order_type=OrderType.LIMIT, price=99)
        result = self.engine(strategy).run(self.tape([
            [0, 'Insert', 'b', 'B', 1, 99, 'G'],
            [.001, 'Insert', 'a', 'A', 10, 101, 'G'],
            [.010, 'Insert', 'b2', 'B', 1, 98, 'G'],
            [.012, 'Insert', 'sell', 'A', 2, 99, 'F'],
            [.020, 'Insert', 'a2', 'A', 1, 102, 'G']]))
        self.assertEqual((result.cash, result.inventory, result.pnl), (-99, 1, -1))
        self.assertIn(OrderStatus.FILLED, [e.status for e in strategy.updates])

    def test_penalty_is_accrued_over_actual_exposure_time(self):
        result = self.engine(BuyOnce(quantity=101)).run(self.tape([
            [0, 'Insert', 'b', 'B', 1000, 99, 'G'],
            [.001, 'Insert', 'a', 'A', 1000, 101, 'G'],
            [1.006, 'Insert', 'a2', 'A', 1, 102, 'G']]))
        self.assertEqual(result.breach_penalty, 10000)
        self.assertEqual((result.cash, result.inventory, result.pnl), (-10201, 101, -10202))

    def test_pending_orders_drain_past_last_market_event(self):
        engine = self.engine(BuyOnce())
        result = engine.run(self.tape([
            [0, 'Insert', 'b', 'B', 10, 99, 'G'],
            [.001, 'Insert', 'a', 'A', 10, 101, 'G']]), end_us=1001)
        self.assertEqual((engine.last_event_us, engine.current_ts_us), (1000, 6000))
        self.assertEqual(result.pnl, -2)

    def test_empty_window_and_invalid_bounds_are_rejected(self):
        path = self.window_tape()
        for start, end in ((-1, 3), (5, 5), (True, 10), (4000000, 5000000)):
            with self.subTest(start=start, end=end), self.assertRaises(ValueError):
                self.engine(BuyOnce()).run(path, start_us=start, end_us=end)

    def test_strategy_parameters_are_explicit_constructor_arguments(self):
        strategy_path = Path(self.directory.name) / 'strategy.py'
        strategy_path.write_text('from simulator.strategy import BaseStrategy\n'
                                 'class Strategy(BaseStrategy):\n'
                                 ' def __init__(self, quantity=1):\n'
                                 '  super().__init__(); self.quantity=quantity\n')
        self.assertEqual(load_strategy_from_file(strategy_path, parameters={'quantity': 4}).quantity, 4)
        self.assertEqual(load_strategy_from_file(strategy_path).quantity, 1)
        with self.assertRaises(TypeError):
            load_strategy_from_file(strategy_path, parameters={'unknown': 4})


if __name__ == '__main__':
    unittest.main()
