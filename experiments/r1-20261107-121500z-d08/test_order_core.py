"""Synthetic engine checks only: no economic tape, tracker run, or PnL claim."""

import csv
import itertools
from pathlib import Path
import random
import tempfile
import unittest

from simulator.main import load_strategy_from_file
from simulator.models import OrderRequest, OrderStatus, OrderType, PrivateOrderEvent, Side
from simulator.simulator import ExchangeSimulator, SimulationConfig
from simulator.strategy import BaseStrategy

from order_core import OrderCore


HERE = Path(__file__).resolve().parent


def request(side=Side.BUY, quantity=1, price=99, kind=OrderType.LIMIT):
    return OrderRequest(side=side, quantity=quantity, price=price, order_type=kind)


class FixtureStrategy(BaseStrategy):
    def __init__(self, script, limit=20, max_orders=40):
        super().__init__()
        self.core = OrderCore(limit, max_orders)
        self.script = script
        self.updates = []
        self.observations = []
        self.private_accounts = []
        self.ids = []

    def on_order_book_change(self, snapshot, trades):
        self.observations.append((snapshot, trades))
        self.script(self, snapshot)

    def on_private_order_update(self, event):
        self.core.on_private(event)
        self.updates.append(event)
        self.private_accounts.append((self.core.inventory, self.core.cash))

    def send(self, order):
        order_id = self.core.submit(self, order)
        self.ids.append(order_id)
        return order_id


class OrderCoreChecks(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)

    def run_fixture(self, strategy, rows, start_us=None, end_us=None):
        path = self.root / 'synthetic.csv'
        ledger_path = self.root / 'trades.csv'
        with path.open('w', newline='') as stream:
            writer = csv.writer(stream)
            writer.writerow(['Time', 'Operation', 'OrderId', 'Side', 'Volume', 'Price', 'Lifespan'])
            writer.writerows(rows)
        engine = ExchangeSimulator(strategy, SimulationConfig(
            order_accept_delay_ms=5, public_depth=20,
            max_position=100, max_potential_position=1000,
            position_breach_penalty_per_second=10000,
            trade_log_path=ledger_path,
        ))
        result = engine.run(path, start_us=start_us, end_us=end_us)
        inventory = cash = volume = matches = 0
        with ledger_path.open(newline='') as stream:
            for row in csv.DictReader(stream):
                self.assertFalse(row['taker_owner'] == row['maker_owner'] == 'user')
                if row['taker_owner'] != 'user' and row['maker_owner'] != 'user':
                    continue
                sign = 1 if row['taker_side'] == 'B' else -1
                if row['maker_owner'] == 'user':
                    sign = -sign
                quantity, price = int(row['quantity']), int(row['price'])
                inventory += sign * quantity
                cash -= sign * quantity * price
                volume += quantity
                matches += 1
        core = strategy.core
        self.assertEqual((core.inventory, core.cash, core.filled_volume, core.fill_events),
                         (inventory, cash, volume, matches))
        self.assertEqual((result.inventory, result.cash, result.traded_volume), (inventory, cash, volume))
        self.assertEqual(result.breach_penalty, 0)
        expected_inventory = expected_cash = 0
        sides = strategy.sent_requests
        for event, account in zip(strategy.updates, strategy.private_accounts, strict=True):
            if event.status in (OrderStatus.PARTIALLY_FILLED, OrderStatus.FILLED):
                sign = 1 if sides[event.order_id] == Side.BUY else -1
                expected_inventory += sign * event.filled_quantity
                expected_cash -= sign * event.filled_quantity * event.fill_price
            self.assertEqual(account, (expected_inventory, expected_cash))
        for side in (Side.BUY, Side.SELL):
            self.assertEqual(core.reserved(side), engine.book.resting_user_quantity(side))
        for order_id, order in core.orders.items():
            self.assertEqual(order.remaining, engine.book.get(order_id).remaining_quantity)
        self.assertFalse(engine._pending)
        return engine, result

    def strategy(self, script, **kwargs):
        strategy = FixtureStrategy(script, **kwargs)
        strategy.sent_requests = {}
        original = strategy.send_order

        def record(order):
            order_id = original(order)
            strategy.sent_requests[order_id] = order.side
            return order_id

        strategy.send_order = record
        return strategy

    def test_send_reserves_both_sides_before_accept_and_cancel_before_accept(self):
        def script(s, snapshot):
            if s.ids:
                return
            buy = s.send(request(quantity=20, price=90))
            sell = s.send(request(Side.SELL, 20, 110))
            self.assertEqual(s.updates, [])
            self.assertEqual((s.core.capacity(Side.BUY), s.core.capacity(Side.SELL)), (0, 0))
            self.assertIsNone(s.send(request(price=90)))
            self.assertIsNone(s.send(request(Side.SELL, price=110)))
            self.assertTrue(s.core.cancel(s, buy))
            self.assertFalse(s.core.cancel(s, buy))
            self.assertEqual(s.core.reserved(Side.BUY), 20)
            self.assertIn(sell, s.core.orders)

        strategy = self.strategy(script)
        engine, _ = self.run_fixture(strategy, [[0, 'Insert', 'b', 'B', 1, 80, 'G']])
        self.assertEqual(engine.current_ts_us, 5000)
        self.assertEqual(strategy.core.reserved(Side.BUY), 0)
        self.assertEqual(strategy.core.reserved(Side.SELL), 20)

    def test_synchronous_multimatch_fill_increments_and_no_public_double_count(self):
        def script(s, snapshot):
            if snapshot.timestamp_us == 1000:
                s.send(request(quantity=5, price=102, kind=OrderType.IOC))

        strategy = self.strategy(script)
        self.run_fixture(strategy, [
            [0, 'Insert', 'a1', 'A', 2, 101, 'G'],
            [.001, 'Insert', 'a2', 'A', 3, 102, 'G'],
            [.020, 'Insert', 'b', 'B', 1, 90, 'G'],
        ])
        self.assertEqual([(e.filled_quantity, e.remaining_quantity, e.timestamp_us)
                          for e in strategy.updates if e.filled_quantity], [(2, 3, 6000), (3, 0, 6000)])
        self.assertEqual(strategy.private_accounts, [(0, 0), (2, -202), (5, -508)])
        self.assertEqual(len(strategy.observations[-1][1]), 2)
        self.assertFalse(strategy.core.orders)

    def test_partial_ioc_discards_residual_and_releases_capacity(self):
        strategy = self.strategy(lambda s, book: s.send(request(quantity=5, price=101, kind=OrderType.IOC))
                                 if not s.ids else None)
        self.run_fixture(strategy, [[0, 'Insert', 'a', 'A', 2, 101, 'G']])
        self.assertEqual([e.status for e in strategy.updates],
                         [OrderStatus.ACCEPTED, OrderStatus.PARTIALLY_FILLED, OrderStatus.CANCELED])
        self.assertEqual(strategy.updates[-1].remaining_quantity, 3)
        self.assertEqual(strategy.core.capacity(Side.BUY), 18)
        self.assertFalse(strategy.core.orders)

    def test_no_liquidity_ioc_releases_all_capacity(self):
        strategy = self.strategy(lambda s, book: s.send(request(kind=OrderType.IOC)) if not s.ids else None)
        self.run_fixture(strategy, [[0, 'Insert', 'b', 'B', 2, 90, 'G']])
        self.assertFalse(strategy.core.orders)
        self.assertEqual(strategy.core.capacity(Side.BUY), 20)

    def test_pending_cancel_partial_fill_and_cancel_confirmation(self):
        def script(s, book):
            if book.timestamp_us == 0:
                s.send(request(quantity=4, price=100))
            if book.timestamp_us == 10000:
                self.assertTrue(s.core.cancel(s, s.ids[0]))
                self.assertEqual(s.core.reserved(Side.BUY), 4)
            if book.timestamp_us == 12000:
                self.assertTrue(s.core.orders[s.ids[0]].cancel_pending)
                self.assertEqual(s.core.reserved(Side.BUY), 2)
                self.assertEqual(s.core.capacity(Side.BUY), 16)

        strategy = self.strategy(script)
        self.run_fixture(strategy, [
            [0, 'Insert', 'b', 'B', 1, 90, 'G'],
            [.010, 'Insert', 'a', 'A', 1, 110, 'G'],
            [.012, 'Insert', 'sell', 'A', 2, 100, 'F'],
        ])
        self.assertEqual(strategy.updates[-1].status, OrderStatus.CANCELED)
        self.assertEqual(strategy.updates[-1].timestamp_us, 15000)
        self.assertFalse(strategy.core.orders)

    def test_fill_beats_cancel_then_late_cancel_rejection_does_not_undo_fill(self):
        def script(s, book):
            if book.timestamp_us == 0:
                s.send(request(quantity=2, price=100))
            if book.timestamp_us == 10000:
                s.core.cancel(s, s.ids[0])

        strategy = self.strategy(script)
        self.run_fixture(strategy, [
            [0, 'Insert', 'b', 'B', 1, 90, 'G'],
            [.010, 'Insert', 'a', 'A', 1, 110, 'G'],
            [.012, 'Insert', 'sell', 'A', 2, 100, 'F'],
        ])
        self.assertEqual(strategy.updates[-1].status, OrderStatus.REJECTED)
        self.assertEqual(strategy.core.action_rejections, 1)
        self.assertEqual((strategy.core.inventory, strategy.core.cash), (2, -200))
        self.assertFalse(strategy.core.orders)

    def test_cancel_due_at_market_timestamp_precedes_market_fill(self):
        def script(s, book):
            if book.timestamp_us == 0:
                s.send(request(quantity=2, price=100))
            if book.timestamp_us == 10000:
                s.core.cancel(s, s.ids[0])

        strategy = self.strategy(script)
        self.run_fixture(strategy, [
            [0, 'Insert', 'b', 'B', 1, 90, 'G'],
            [.010, 'Insert', 'a', 'A', 1, 110, 'G'],
            [.015, 'Insert', 'sell', 'A', 2, 100, 'F'],
        ])
        self.assertEqual(strategy.updates[-1].status, OrderStatus.CANCELED)
        self.assertEqual(strategy.updates[-1].timestamp_us, 15000)
        self.assertEqual(strategy.core.filled_volume, 0)
        self.assertFalse(strategy.core.orders)

    def test_rejected_new_ioc_with_pending_cancel_releases_reservation(self):
        def script(s, book):
            if not s.ids:
                order_id = s.send(request(quantity=1001, price=101, kind=OrderType.IOC))
                s.core.cancel(s, order_id)

        strategy = self.strategy(script, limit=2000)
        self.run_fixture(strategy, [[0, 'Insert', 'a', 'A', 2000, 101, 'G']])
        self.assertEqual([e.status for e in strategy.updates], [OrderStatus.REJECTED, OrderStatus.REJECTED])
        self.assertEqual((strategy.core.send_rejections, strategy.core.action_rejections), (1, 1))
        self.assertFalse(strategy.core.orders)

    def test_accepted_order_survives_rejected_action(self):
        def script(s, book):
            if book.timestamp_us == 0:
                s.send(request(quantity=3, price=100))
            if book.timestamp_us == 10000:
                s.modify_order(s.ids[0], 3)  # Real engine rejects a non-reduction.
            if book.timestamp_us == 20000:
                self.assertEqual(s.core.reserved(Side.BUY), 2)

        strategy = self.strategy(script)
        self.run_fixture(strategy, [
            [0, 'Insert', 'b', 'B', 1, 90, 'G'],
            [.010, 'Insert', 'a', 'A', 1, 110, 'G'],
            [.020, 'Insert', 'sell', 'A', 1, 100, 'F'],
        ])
        self.assertEqual(strategy.core.action_rejections, 1)
        self.assertEqual(strategy.core.reserved(Side.BUY), 2)

    def test_self_trade_prevention_keeps_opposing_reservations(self):
        def script(s, book):
            if not s.ids:
                s.send(request(Side.SELL, 2, 100))
                s.send(request(Side.BUY, 2, 100, OrderType.IOC))

        strategy = self.strategy(script)
        self.run_fixture(strategy, [[0, 'Insert', 'b', 'B', 1, 90, 'G']])
        self.assertEqual(strategy.core.filled_volume, 0)
        self.assertEqual(strategy.core.reserved(Side.SELL), 2)
        self.assertEqual(strategy.core.reserved(Side.BUY), 0)

    def test_cold_start_reconstructs_prefix_and_eof_updates_without_public_callback(self):
        def script(s, book):
            if not s.ids:
                self.assertEqual((s.core.inventory, s.core.cash), (0, 0))
                self.assertEqual(book.asks[0].order_id, 'a')
                self.assertEqual(s.observations[0][1], [])
                s.send(request(quantity=2, price=101, kind=OrderType.IOC))

        strategy = self.strategy(script)
        engine, _ = self.run_fixture(strategy, [
            [0, 'Insert', 'b', 'B', 10, 99, 'G'],
            [.001, 'Insert', 'a', 'A', 10, 101, 'G'],
            [.002, 'Insert', 'historical_trade', 'B', 1, 101, 'F'],
            [.010, 'Insert', 'last', 'B', 1, 98, 'G'],
            [.020, 'Insert', 'excluded', 'A', 20, 1, 'G'],
        ], start_us=10000, end_us=10001)
        self.assertEqual((engine.last_event_us, engine.current_ts_us), (10000, 15000))
        self.assertEqual(len(strategy.observations), 1)
        self.assertEqual(strategy.private_accounts[-1], (2, -202))

    def test_fill_direction_and_asymmetric_capacity_for_sell(self):
        strategy = self.strategy(lambda s, book: s.send(request(Side.SELL, 4, 99, OrderType.IOC))
                                 if not s.ids else None)
        self.run_fixture(strategy, [[0, 'Insert', 'b', 'B', 4, 99, 'G']])
        self.assertEqual((strategy.core.inventory, strategy.core.cash), (-4, 396))
        self.assertEqual((strategy.core.capacity(Side.BUY), strategy.core.capacity(Side.SELL)), (24, 16))

    def test_bounded_cleanup_over_generated_engine_histories(self):
        # Four reproducible histories include resting orders, IOC sweeps, cancels,
        # delayed fills and capacity-denied sends. All ledger checks run per seed.
        for seed in (11, 23, 47, 101):
            with self.subTest(seed=seed):
                rng = random.Random(seed)

                def script(s, book):
                    if s.core.orders and rng.random() < .6:
                        s.core.cancel(s, rng.choice(list(s.core.orders)))
                    side = rng.choice([Side.BUY, Side.SELL])
                    s.send(request(side, rng.randint(1, 4), rng.choice([98, 99, 100, 101, 102]),
                                   rng.choice([OrderType.IOC, OrderType.LIMIT])))
                    self.assertLessEqual(len(s.core.orders), 8)
                    self.assertLessEqual(s.core.inventory + s.core.reserved(Side.BUY), 20)
                    self.assertGreaterEqual(s.core.inventory - s.core.reserved(Side.SELL), -20)

                rows = []
                for index in range(300):
                    side = 'B' if index % 2 else 'A'
                    rows.append([index * .003, 'Insert', f'm{index}', side, 5,
                                 101 if side == 'B' else 99, 'F' if index % 3 else 'G'])
                self.run_fixture(self.strategy(script, max_orders=8), rows)

    def test_completed_order_history_is_not_retained(self):
        def script(s, book):
            s.send(request(kind=OrderType.IOC))
            self.assertEqual(len(s.core.orders), 1)

        strategy = self.strategy(script, max_orders=1)
        self.run_fixture(strategy, [[index * .01, 'Insert', f'b{index}', 'B', 1, 90, 'G']
                                    for index in range(1000)])
        self.assertFalse(strategy.core.orders)
        self.assertEqual(len(strategy.updates), 2000)

    def test_copied_core_loads_as_standalone_no_argument_strategy(self):
        source = (HERE / 'order_core.py').read_text()
        source += '\nclass StandaloneStrategy(BaseStrategy):\n'
        source += '    def __init__(self):\n        super().__init__()\n        self.core = OrderCore()\n'
        source += '    def on_private_order_update(self, event):\n        self.core.on_private(event)\n'
        source += '    def on_order_book_change(self, snapshot, trades):\n        pass\n'
        path = self.root / 'standalone.py'
        path.write_text(source)
        strategy = load_strategy_from_file(path)
        self.assertEqual(strategy.core.position_limit, 20)


class ControlledEventChecks(unittest.TestCase):
    def core_with_order(self, quantity=3, side=Side.BUY):
        core = OrderCore()

        class Sender:
            def send_order(self, order):
                return 'controlled'

            def cancel_order(self, order_id):
                pass

        sender = Sender()
        core.submit(sender, request(side, quantity=quantity))
        core.on_private(PrivateOrderEvent(timestamp_us=5000, order_id='controlled',
                                         status=OrderStatus.ACCEPTED, remaining_quantity=quantity))
        return core, sender

    def test_order_count_cap_includes_pending_cancels(self):
        core, sender = self.core_with_order()
        core.max_orders = 1
        core.cancel(sender, 'controlled')
        self.assertIsNone(core.submit(sender, request(Side.SELL, price=110)))
        core.on_private(PrivateOrderEvent(timestamp_us=10000, order_id='controlled',
                                         status=OrderStatus.CANCELED, remaining_quantity=3))
        self.assertEqual(core.submit(sender, request(Side.SELL, price=110)), 'controlled')

    def test_unknown_fill_fails_loudly_instead_of_losing_accounting(self):
        with self.assertRaises(ValueError):
            OrderCore().on_private(PrivateOrderEvent(timestamp_us=10000, order_id='unknown',
                status=OrderStatus.FILLED, filled_quantity=1, fill_price=99))

    def test_cancel_rejection_does_not_release_live_quantity(self):
        core, sender = self.core_with_order()
        core.cancel(sender, 'controlled')
        core.on_private(PrivateOrderEvent(timestamp_us=6000, order_id='controlled',
                                         status=OrderStatus.REJECTED, message='cancel rejected'))
        self.assertEqual(core.reserved(Side.BUY), 3)
        self.assertFalse(core.orders['controlled'].cancel_pending)
        self.assertTrue(core.cancel(sender, 'controlled'))

    def test_duplicate_partial_fill_fails_without_double_accounting(self):
        core, _ = self.core_with_order()
        event = PrivateOrderEvent(timestamp_us=6000, order_id='controlled',
                                  status=OrderStatus.PARTIALLY_FILLED, filled_quantity=1,
                                  remaining_quantity=2, fill_price=99)
        core.on_private(event)
        with self.assertRaises(ValueError):
            core.on_private(event)
        self.assertEqual((core.inventory, core.cash), (1, -99))

    def test_all_partial_fill_partitions_with_cancel_match_reference(self):
        # Exhaust every sequence of 1/2-lot matches up to total size 6, for both
        # directions and cancellation before/after each match boundary.
        histories = 0
        for side in (Side.BUY, Side.SELL):
            for length in range(1, 5):
                for increments in itertools.product((1, 2), repeat=length):
                    total = sum(increments)
                    if total > 6:
                        continue
                    for cancel_at in range(length + 1):
                        core, sender = self.core_with_order(total, side)
                        remaining = total
                        for index, quantity in enumerate(increments):
                            if index == cancel_at:
                                core.cancel(sender, 'controlled')
                            remaining -= quantity
                            core.on_private(PrivateOrderEvent(timestamp_us=6000 + index,
                                order_id='controlled', status=OrderStatus.FILLED if not remaining
                                else OrderStatus.PARTIALLY_FILLED, filled_quantity=quantity,
                                remaining_quantity=remaining, fill_price=100 + index))
                            expected = sum(increments[:index + 1])
                            sign = 1 if side == Side.BUY else -1
                            self.assertEqual(core.inventory, sign * expected)
                            self.assertEqual(core.cash, -sign * sum(q * (100 + i)
                                for i, q in enumerate(increments[:index + 1])))
                            self.assertEqual(core.reserved(side), remaining)
                        self.assertFalse(core.orders)
                        histories += 1
        self.assertEqual(histories, 206)


if __name__ == '__main__':
    unittest.main()
