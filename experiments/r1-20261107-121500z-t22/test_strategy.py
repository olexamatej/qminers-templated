"""Controlled histories against final standalone bytes; no economic tape access."""

import ast
import csv
import hashlib
from pathlib import Path
import random
import tempfile
import unittest

from simulator.main import load_strategy_from_file
from simulator.models import BookOrderView, OrderStatus, OrderType, Side
import importlib.util
import math

from research.round1_execution_20261107 import causal as producer
from simulator.simulator import ExchangeSimulator, SimulationConfig


HERE = Path(__file__).resolve().parent
SOURCE = HERE / 'strategy.py'
CORE_SHA256 = '2a65166f0703b90020ad7c8f8e2b1c50159baf5b7f426c532357ff786878e735'
PREFIX = [
    [0, 'Insert', 'bid', 'B', 1, 100, 'G'],
    [.001, 'Insert', 'ask', 'A', 1, 110, 'G'],
]


def tick(time, name='tick'):
    return [time, 'Cancel', name, '', '', '', '']


class EventOFIMakerChecks(unittest.TestCase):
    def strategy(self, **params):
        return load_strategy_from_file(SOURCE, parameters=params)

    def run_fixture(self, rows, *, params=None, start_us=10000, end_us=None):
        strategy = self.strategy(**(params or {}))
        actions, private, observations = [], [], []
        sent = {}
        public_active = False
        reference = [0, 0, 0, 0]  # inventory, cash, volume, fill events
        send = strategy.send_order
        cancel = strategy.cancel_order
        on_public = strategy.on_order_book_change
        on_private = strategy.on_private_order_update

        def assert_bounds():
            core = strategy.core
            self.assertLessEqual(len(core.orders), 2)
            for side in (Side.BUY, Side.SELL):
                self.assertLessEqual(sum(o.side == side for o in core.orders.values()), 1)
            self.assertLessEqual(core.inventory + core.reserved(Side.BUY), core.position_limit)
            self.assertGreaterEqual(core.inventory - core.reserved(Side.SELL), -core.position_limit)

        def record_send(request):
            self.assertTrue(public_active, 'private callbacks must not send')
            self.assertFalse(any(o.side == request.side for o in strategy.core.orders.values()),
                             'must not replace a live or in-flight order')
            self.assertEqual(request.order_type, OrderType.LIMIT)
            self.assertLessEqual(request.quantity, strategy.core.capacity(request.side))
            order_id = send(request)
            sent[order_id] = request
            actions.append(('send', strategy.now_us(), order_id, request.side, request.price))
            return order_id

        def record_cancel(order_id):
            self.assertTrue(public_active, 'private callbacks must not cancel')
            order = strategy.core.orders[order_id]
            self.assertFalse(order.cancel_pending, 'must not repeat an in-flight cancel')
            actions.append(('cancel', strategy.now_us(), order_id, order.side, order.price))
            cancel(order_id)

        def record_public(snapshot, trades):
            nonlocal public_active
            public_active = True
            try:
                on_public(snapshot, trades)
            finally:
                public_active = False
            assert_bounds()
            observations.append((snapshot.timestamp_us, [
                (key, value.side, value.remaining, value.cancel_pending)
                for key, value in strategy.core.orders.items()]))

        def record_private(event):
            on_private(event)
            if event.status in (OrderStatus.PARTIALLY_FILLED, OrderStatus.FILLED):
                sign = 1 if sent[event.order_id].side == Side.BUY else -1
                reference[0] += sign * event.filled_quantity
                reference[1] -= sign * event.filled_quantity * event.fill_price
                reference[2] += event.filled_quantity
                reference[3] += 1
            core = strategy.core
            self.assertEqual([core.inventory, core.cash, core.filled_volume, core.fill_events], reference)
            assert_bounds()
            private.append(event)

        strategy.send_order = record_send
        strategy.cancel_order = record_cancel
        strategy.on_order_book_change = record_public
        strategy.on_private_order_update = record_private
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'controlled.csv'
            ledger_path = Path(directory) / 'trades.csv'
            with path.open('w', newline='') as stream:
                writer = csv.writer(stream)
                writer.writerow(['Time', 'Operation', 'OrderId', 'Side', 'Volume', 'Price', 'Lifespan'])
                writer.writerows(rows)
            engine = ExchangeSimulator(strategy, SimulationConfig(
                order_accept_delay_ms=5, public_depth=20, max_position=100,
                max_potential_position=1000, position_breach_penalty_per_second=10000,
                trade_log_path=ledger_path))
            result = engine.run(path, start_us=start_us, end_us=end_us)
            ledger_reference = [0, 0, 0, 0]
            with ledger_path.open(newline='') as stream:
                for row in csv.DictReader(stream):
                    self.assertFalse(row['maker_owner'] == row['taker_owner'] == 'user')
                    if row['maker_owner'] != 'user' and row['taker_owner'] != 'user':
                        continue
                    sign = 1 if row['taker_side'] == 'B' else -1
                    if row['maker_owner'] == 'user':
                        sign = -sign
                    quantity, price = int(row['quantity']), int(row['price'])
                    ledger_reference[0] += sign * quantity
                    ledger_reference[1] -= sign * quantity * price
                    ledger_reference[2] += quantity
                    ledger_reference[3] += 1
            self.assertEqual(reference, ledger_reference)
            self.assertEqual([result.inventory, result.cash, result.traded_volume], reference[:3])
            self.assertEqual(result.breach_penalty, 0)
            self.assertFalse(engine._pending)
            for side in (Side.BUY, Side.SELL):
                self.assertEqual(strategy.core.reserved(side), engine.book.resting_user_quantity(side))
            for order_id, order in strategy.core.orders.items():
                self.assertEqual(order.remaining, engine.book.get(order_id).remaining_quantity)
        self.assertEqual(strategy.send_count, sum(a[0] == 'send' for a in actions))
        self.assertEqual(strategy.cancel_count, sum(a[0] == 'cancel' for a in actions))
        return strategy, engine, actions, private, observations

    def test_exact_core_and_standalone_defaults(self):
        source = SOURCE.read_bytes()
        core = source.split(b'\n\nfrom simulator.models import OrderBookSnapshot, OrderType, Trade')[0]
        self.assertEqual(hashlib.sha256(core).hexdigest(), CORE_SHA256)
        tree = ast.parse(source)
        subclasses = [n.name for n in tree.body if isinstance(n, ast.ClassDef)
                      and any(isinstance(b, ast.Name) and b.id == 'BaseStrategy' for b in n.bases)]
        self.assertEqual(subclasses, ['EventOFIMakerStrategy'])
        for n in ast.walk(tree):
            if isinstance(n, ast.ImportFrom):
                self.assertIn(n.module, ('simulator.models', 'simulator.strategy'))
            self.assertNotIsInstance(n, ast.Import)
        s = self.strategy()
        self.assertEqual((s.quantity, s.core.position_limit, s.refresh_us, s.quote_offset),
                         (1, 20, 100000, 0))
        self.assertLess(len(source), 1024*1024)

    def test_d02_anchors_and_s11_formula_correspondence(self):
        spec = importlib.util.spec_from_file_location('s11_ofi_reference',
            HERE.parent/'r1-20261107-121500z-s11/ofi.py')
        # S11 dataclasses require their module registered during loading.
        import sys
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
        rng = random.Random(20261107)
        cases = [((100, 102, 5, 6), (100, 102, 8, 4), 5),
                 ((100, 102, 5, 6), (101, 103, 8, 4), 14)]
        for _ in range(1000):
            old = (rng.randrange(98, 102), rng.randrange(103, 107),
                   rng.randrange(1, 50), rng.randrange(1, 50))
            new = (rng.randrange(98, 102), rng.randrange(103, 107),
                   rng.randrange(1, 50), rng.randrange(1, 50))
            def bbo(q):
                return module.BBO(module.Touch(q[0], q[2]), module.Touch(q[1], q[3]))
            cases.append((old, new, module.event_ofi(bbo(old), bbo(new))))
        for old, new, expected in cases:
            self.assertEqual(producer.ofi(old, new), (expected, 1))
            flow = self.strategy().ofi
            flow.update(0, old)
            self.assertEqual(flow.update(100000, new), expected)
        self.assertEqual(producer.ofi((100, math.nan, 5, 0), (100, 102, 8, 4)), (0, 0))

    def test_every_event_reversal_not_endpoint_feature(self):
        f = self.strategy().ofi
        first = (100, 102, 10, 12)
        f.update(0, first)
        f.update(150000, (101, 102, 7, 12))
        f.update(160000, (101, 102, 7, 12))
        self.assertEqual(f.update(200000, (100, 102, 20, 12)), 0)
        self.assertEqual(producer.ofi(first, (100, 102, 20, 12)), (10, 1))
        self.assertEqual(f.update(250000, (100, 102, 20, 12)), -7)
        self.assertEqual(f.update(300000, (100, 102, 20, 12)), 0)

    def test_warmup_invalid_transitions_and_exact_recovery(self):
        f = self.strategy().ofi
        full = (100, 102, 5, 6)
        self.assertIsNone(f.update(10000, full))
        self.assertIsNone(f.update(109999, full))
        self.assertEqual(f.update(110000, full), 0)
        self.assertIsNone(f.update(120000, None))
        self.assertIsNone(f.update(120000, full))
        self.assertIsNone(f.update(219999, full))
        self.assertEqual(f.update(220000, full), 0)
        with self.assertRaises(ValueError):
            f.update(219999, full)

    def test_equal_times_preserve_intermediate_values(self):
        f = self.strategy().ofi
        f.update(0, (100, 102, 10, 12))
        self.assertEqual(f.update(100000, (101, 102, 7, 12)), 7)
        self.assertEqual(f.update(100000, (100, 102, 20, 12)), 0)
        self.assertEqual(f.count, 1)
        self.assertEqual(f.update(200000, (100, 102, 20, 12)), 0)
        self.assertEqual(f.count, 0)

    def test_generated_window_oracle_and_bounded_ring(self):
        f = self.strategy().ofi
        previous = (100, 102, 10, 12)
        f.update(0, previous)
        history = []
        rng = random.Random(22)
        now = 0
        for _ in range(3000):
            now += rng.randrange(0, 10000)
            current = (rng.randrange(98, 102), rng.randrange(103, 107),
                       rng.randrange(1, 50), rng.randrange(1, 50))
            history.append((now, producer.ofi(previous, current)[0]))
            actual = f.update(now, current)
            expected = sum(v for t, v in history if now-100000 < t <= now)
            self.assertEqual(actual, expected if now >= 100000 else None)
            previous = current
        dense = self.strategy().ofi
        dense.update(0, (100, 102, 1, 1))
        for t in range(1, 200002):
            actual = dense.update(t, (100, 102, 1+t%2, 1))
            self.assertLessEqual(dense.count, 100000)
        self.assertEqual((len(dense.times), len(dense.values)), (100000, 100000))
        self.assertEqual(actual, 0)

    def test_market_owned_touch_aggregation(self):
        s = self.strategy()
        views = [BookOrderView('own', Side.BUY, 105, 20, 'user'),
                 BookOrderView('b1', Side.BUY, 100, 1, 'market'),
                 BookOrderView('b2', Side.BUY, 100, 2, 'market'),
                 BookOrderView('b3', Side.BUY, 99, 99, 'market')]
        self.assertEqual(s.market_touch(views, Side.BUY), (100, 3))
        self.assertIsNone(s.market_touch(views[:1], Side.BUY))

    def test_warm_neutral_no_churn_and_delayed_activation(self):
        s, _, actions, private, observations = self.run_fixture(PREFIX + [tick(t) for t in
            (.010, .109999, .110, .111, .114999, .115, .210, .310)])
        self.assertEqual([(a[0], a[1], a[3]) for a in actions],
                         [('send', 110000, Side.BUY), ('send', 110000, Side.SELL)])
        self.assertTrue(all(not orders for _, orders in observations[:2]))
        self.assertEqual([(e.status, e.timestamp_us) for e in private],
                         [(OrderStatus.ACCEPTED, 115000), (OrderStatus.ACCEPTED, 115000)])
        self.assertEqual(s.ofi.value, 0)

    def test_fixed_sign_gates_and_cancels_without_waiting_refresh(self):
        rows = PREFIX + [tick(.010), tick(.110),
            [.120, 'Insert', 'b2', 'B', 1, 100, 'G'], tick(.125), tick(.210),
            [.220, 'Cancel', 'b2', '', '', '', ''], tick(.225), tick(.310)]
        _, _, actions, _, _ = self.run_fixture(rows)
        self.assertEqual([(a[0], a[1], a[3]) for a in actions], [
            ('send', 110000, Side.BUY), ('send', 110000, Side.SELL),
            ('cancel', 120000, Side.SELL), ('cancel', 220000, Side.BUY),
            ('send', 310000, Side.SELL)])

    def test_pending_send_invalidated_before_activation_and_eof_drain(self):
        rows = PREFIX + [tick(.010), tick(.110),
                        [.111, 'Cancel', 'bid', '', '', '', ''], tick(.112)]
        s, engine, actions, private, _ = self.run_fixture(rows)
        self.assertEqual([(a[0], a[1]) for a in actions],
                         [('send', 110000), ('send', 110000),
                          ('cancel', 111000), ('cancel', 111000)])
        self.assertEqual(engine.current_ts_us, 116000)
        self.assertEqual(len(s.core.orders), 0)
        self.assertEqual([e.status for e in private].count(OrderStatus.CANCELED), 2)

    def test_partial_fill_during_cancel_and_full_fill_late_rejection(self):
        for quantity, sell_qty, statuses in [
            (4, 2, [OrderStatus.ACCEPTED, OrderStatus.PARTIALLY_FILLED, OrderStatus.CANCELED]),
            (1, 1, [OrderStatus.ACCEPTED, OrderStatus.FILLED, OrderStatus.REJECTED])]:
            with self.subTest(quantity=quantity):
                rows = PREFIX + [tick(.010), tick(.110),
                    [.120, 'Cancel', 'bid', '', '', '', ''],
                    [.122, 'Insert', 'sell', 'A', sell_qty, 100, 'F']]
                s, engine, actions, private, _ = self.run_fixture(rows, params={'quantity': quantity})
                buy = next(a[2] for a in actions if a[0] == 'send' and a[3] == Side.BUY)
                self.assertEqual([e.status for e in private if e.order_id == buy], statuses)
                self.assertEqual((s.core.inventory, s.core.cash), (sell_qty, -100*sell_qty))
                self.assertEqual(engine.current_ts_us, 125000)

    def test_inventory_cap_still_reserves_all_inflight_orders(self):
        rows = PREFIX + [tick(.010), tick(.110),
            [.120, 'Cancel', 'bid', '', '', '', ''],
            [.122, 'Insert', 'sell', 'A', 20, 100, 'F'],
            [.130, 'Insert', 'newbid', 'B', 5, 99, 'G'], tick(.230),
            [.240, 'Insert', 'morebid', 'B', 1, 99, 'G'], tick(.330)]
        s, _, actions, _, _ = self.run_fixture(rows, params={'quantity': 20})
        self.assertEqual(s.core.inventory, 20)
        self.assertEqual(s.core.capacity(Side.BUY), 0)
        self.assertEqual(sum(a[0] == 'send' and a[3] == Side.BUY for a in actions), 1)

    def test_prefix_and_changed_suffix_do_not_change_decisions(self):
        allowed = PREFIX + [tick(.010), tick(.110)]
        first = self.run_fixture(allowed + [[.200, 'Insert', 'excluded', 'B', 100, 999, 'G']],
                                 end_us=110001)
        second = self.run_fixture(allowed + [[.200, 'Insert', 'excluded', 'A', 100, 1, 'G']],
                                  end_us=110001)
        self.assertEqual(first[2], second[2])
        self.assertEqual(first[4], second[4])
        cold = self.run_fixture(PREFIX + [tick(.110)], start_us=110000)
        self.assertEqual(cold[2], [])

    def test_cancel_due_at_market_timestamp_precedes_fill(self):
        rows = PREFIX + [tick(.010), tick(.110),
            [.120, 'Cancel', 'bid', '', '', '', ''],
            [.125, 'Insert', 'sell', 'A', 1, 100, 'F']]
        s, _, _, private, _ = self.run_fixture(rows)
        self.assertEqual(s.core.filled_volume, 0)
        self.assertEqual([e.status for e in private].count(OrderStatus.CANCELED), 2)

    def test_missing_side_recovery_waits_full_window_and_refresh(self):
        rows = PREFIX + [tick(.010), tick(.110),
            [.120, 'Cancel', 'ask', '', '', '', ''],
            [.130, 'Insert', 'newask', 'A', 1, 110, 'G'],
            tick(.210), tick(.229999), tick(.230), tick(.310)]
        _, _, actions, _, _ = self.run_fixture(rows)
        self.assertEqual([(a[0], a[1]) for a in actions],
                         [('send', 110000), ('send', 110000),
                          ('cancel', 120000), ('cancel', 120000),
                          ('send', 310000), ('send', 310000)])

    def test_invalid_parameters(self):
        for params in ({'quantity': 0}, {'quantity': 21}, {'position_limit': 21},
                       {'quote_offset': -1}, {'refresh_us': -1}):
            with self.subTest(params=params), self.assertRaises(ValueError):
                self.strategy(**params)


if __name__ == '__main__':
    unittest.main()
