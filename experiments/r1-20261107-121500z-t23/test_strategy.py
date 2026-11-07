"""Controlled engine fixtures only. Never open competition data."""

import ast
import csv
import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from simulator.main import load_strategy_from_file
from simulator.models import OrderStatus, OrderType, Side
from simulator.simulator import ExchangeSimulator, SimulationConfig


HERE = Path(__file__).resolve().parent
CORE_HASH = '2a65166f0703b90020ad7c8f8e2b1c50159baf5b7f426c532357ff786878e735'
HEADER = ['Time', 'Operation', 'OrderId', 'Side', 'Volume', 'Price', 'Lifespan']


def insert(t, name, side, quantity, price, lifespan='G'):
    return [t, 'Insert', name, side, quantity, price, lifespan]


def cancel(t, name):
    return [t, 'Cancel', name, '', '', '', '']


def scenario(direction=1, end=8, flow_direction=None, movement=2, touch_quantity=100):
    rows = [insert(0, 'bid', 'B', 100, 99), insert(0, 'ask', 'A', 100, 101)]
    rows += [cancel(i / 10, 'absent') for i in range(1, int(end * 10) + 1)]
    if direction > 0:
        rows += [cancel(4.45, 'ask'), insert(4.45, 'touch', 'A', touch_quantity, 101 + 2 * movement)]
    else:
        rows += [cancel(4.45, 'bid'), insert(4.45, 'touch', 'B', touch_quantity, 99 - 2 * movement)]
    flow = direction if flow_direction is None else flow_direction
    if flow:
        rows.append(insert(4.9, 'aggressor', 'B' if flow > 0 else 'A', 1,
                           110 if flow > 0 else 90, 'F'))
    return sorted(rows, key=lambda row: row[0])


class MomentumChecks(unittest.TestCase):
    def strategy(self, **parameters):
        return load_strategy_from_file(HERE / 'strategy.py', parameters=parameters)

    def run_fixture(self, rows, *, parameters=None, reject_first=False, start_us=None, end_us=None):
        strategy = self.strategy(**(parameters or {}))
        sends, updates, observations = [], [], []
        in_private = False
        original_send = strategy.send_order
        original_public = strategy.on_order_book_change
        original_private = strategy.on_private_order_update

        def send(request):
            self.assertFalse(in_private, 'Private callback sent an action')
            self.assertFalse(strategy.core.orders, 'Second simultaneous intention')
            self.assertEqual(request.order_type, OrderType.IOC)
            order_id = original_send(request)
            sends.append((strategy.now_us(), order_id, request))
            return order_id

        def check_account():
            self.assertLessEqual(abs(strategy.core.inventory), 20)
            self.assertLessEqual(len(strategy.core.orders), 1)
            self.assertLessEqual(strategy.core.inventory + strategy.core.reserved(Side.BUY), 20)
            self.assertGreaterEqual(strategy.core.inventory - strategy.core.reserved(Side.SELL), -20)

        def public(snapshot, trades):
            original_public(snapshot, trades)
            check_account()
            self.assertLessEqual(len(strategy.samples), 52)
            observations.append((snapshot.timestamp_us, strategy.core.inventory, strategy.core.cash,
                                 strategy.signed_volume, tuple(strategy.samples), len(sends)))

        def private(event):
            nonlocal in_private
            in_private = True
            original_private(event)
            updates.append(event)
            check_account()
            in_private = False

        strategy.send_order = send
        strategy.on_order_book_change = public
        strategy.on_private_order_update = private
        with tempfile.TemporaryDirectory() as directory:
            tape = Path(directory) / 'synthetic.csv'
            ledger = Path(directory) / 'trades.csv'
            with tape.open('w', newline='') as stream:
                writer = csv.writer(stream)
                writer.writerow(HEADER)
                writer.writerows(rows)
            engine = ExchangeSimulator(strategy, SimulationConfig(
                order_accept_delay_ms=5, public_depth=20, max_position=100,
                max_potential_position=1000, position_breach_penalty_per_second=10000,
                trade_log_path=ledger))
            reject_calls = 0
            real_risk_check = engine._exceeds_position_limit

            def injected_rejection(side, quantity):
                nonlocal reject_calls
                reject_calls += 1
                return reject_calls == 1 or real_risk_check(side, quantity)

            if reject_first:
                with patch.object(engine, '_exceeds_position_limit', injected_rejection):
                    result = engine.run(tape, start_us=start_us, end_us=end_us)
            else:
                result = engine.run(tape, start_us=start_us, end_us=end_us)
            inventory = cash = volume = 0
            with ledger.open(newline='') as stream:
                for row in csv.DictReader(stream):
                    if row['taker_owner'] != 'user' and row['maker_owner'] != 'user':
                        continue
                    self.assertEqual(row['taker_owner'], 'user')
                    sign = 1 if row['taker_side'] == 'B' else -1
                    quantity, price = int(row['quantity']), int(row['price'])
                    inventory += sign * quantity
                    cash -= sign * quantity * price
                    volume += quantity
            self.assertEqual((strategy.core.inventory, strategy.core.cash, strategy.core.filled_volume),
                             (inventory, cash, volume))
            self.assertEqual((result.inventory, result.cash, result.traded_volume), (inventory, cash, volume))
            self.assertEqual(result.breach_penalty, 0)
            self.assertFalse(strategy.core.orders)
            self.assertFalse(engine._pending)
        return strategy, sends, updates, observations, engine

    def test_exact_core_and_single_standalone_no_argument_subclass(self):
        source = (HERE / 'strategy.py').read_bytes()
        core = (HERE.parent / 'r1-20261107-121500z-d08' / 'order_core.py').read_bytes()
        self.assertEqual(hashlib.sha256(core).hexdigest(), CORE_HASH)
        self.assertEqual(source[:len(core)], core)
        tree = ast.parse(source)
        subclasses = [node for node in tree.body if isinstance(node, ast.ClassDef)
                      and any(isinstance(base, ast.Name) and base.id == 'BaseStrategy' for base in node.bases)]
        self.assertEqual([node.name for node in subclasses], ['MomentumProbe'])
        self.assertEqual(self.strategy().quantity, 1)
        self.assertEqual(self.strategy().core.position_limit, 20)
        self.assertLess(len(source), 1024 * 1024)

    def test_long_and_short_entry_hold_and_flatten(self):
        for direction in (1, -1):
            with self.subTest(direction=direction):
                strategy, sends, updates, _, _ = self.run_fixture(scenario(direction))
                self.assertEqual([t for t, _, _ in sends], [5_000_000, 6_100_000])
                self.assertEqual([r.quantity for _, _, r in sends], [1, 1])
                self.assertEqual([r.side for _, _, r in sends],
                                 [Side.BUY, Side.SELL] if direction > 0 else [Side.SELL, Side.BUY])
                fills = [e for e in updates if e.filled_quantity]
                self.assertEqual([e.timestamp_us for e in fills], [5_005_000, 6_105_000])
                self.assertEqual(strategy.core.inventory, 0)
                self.assertEqual(sends[0][2].price, 105 if direction > 0 else 95)
                self.assertEqual(sends[1][2].price, 99 if direction > 0 else 101)

    def test_threshold_sign_and_warmup(self):
        for kwargs in ({'flow_direction': 0}, {'flow_direction': -1}, {'movement': 1}, {'end': 4.9}):
            with self.subTest(kwargs=kwargs):
                _, sends, _, _, _ = self.run_fixture(scenario(**kwargs))
                self.assertEqual(sends, [])

    def test_all_market_trades_accumulated_between_samples(self):
        rows = scenario(flow_direction=0)
        rows += [insert(4.901, 'buy', 'B', 3, 110, 'F'), insert(4.902, 'sell', 'A', 2, 90, 'F')]
        strategy, sends, _, _, _ = self.run_fixture(sorted(rows, key=lambda row: row[0]))
        self.assertEqual(strategy.signed_volume, 1)
        self.assertEqual(len(sends), 2)

    def test_partial_entry_and_partial_exit_recover_without_new_entry(self):
        rows = scenario(end=7, touch_quantity=3)
        rows += [cancel(6.05, 'bid'), insert(6.05, 'thin-bid', 'B', 1, 99),
                 insert(6.35, 'refill', 'B', 10, 99)]
        strategy, sends, updates, _, _ = self.run_fixture(
            sorted(rows, key=lambda row: row[0]), parameters={'quantity': 3})
        self.assertEqual([r.quantity for _, _, r in sends], [3, 2, 1])
        self.assertEqual([t for t, _, _ in sends], [5_000_000, 6_100_000, 6_400_000])
        self.assertEqual(sum(e.status == OrderStatus.PARTIALLY_FILLED for e in updates), 2)
        self.assertEqual(strategy.core.inventory, 0)

    def test_cancelled_entry_cools_down_and_can_retry(self):
        rows = scenario()
        rows += [cancel(5.001, 'touch'), insert(5.002, 'replacement', 'A', 100, 106),
                 cancel(6.05, 'replacement'), insert(6.05, 'new-touch', 'A', 100, 110)]
        strategy, sends, updates, _, _ = self.run_fixture(sorted(rows, key=lambda row: row[0]))
        self.assertIn(OrderStatus.CANCELED, [e.status for e in updates])
        self.assertEqual([t for t, _, _ in sends], [5_000_000, 6_100_000, 7_200_000])
        self.assertEqual(strategy.core.inventory, 0)

    def test_rejected_entry_releases_reservation_and_enforces_cooldown(self):
        rows = scenario()
        rows += [cancel(6.05, 'touch'), insert(6.05, 'new-touch', 'A', 100, 109)]
        strategy, sends, updates, _, _ = self.run_fixture(sorted(rows, key=lambda row: row[0]), reject_first=True)
        self.assertEqual(updates[0].status, OrderStatus.REJECTED)
        self.assertEqual(strategy.core.send_rejections, 1)
        self.assertEqual([t for t, _, _ in sends], [5_000_000, 6_100_000, 7_200_000])

    def test_exit_cancellation_retries_next_public_sample(self):
        rows = scenario()
        rows += [cancel(6.101, 'bid'), insert(6.35, 'refill', 'B', 100, 98)]
        strategy, sends, updates, _, _ = self.run_fixture(sorted(rows, key=lambda row: row[0]))
        self.assertEqual([t for t, _, _ in sends], [5_000_000, 6_100_000, 6_400_000])
        self.assertIn(OrderStatus.CANCELED, [e.status for e in updates])
        self.assertEqual(strategy.core.inventory, 0)

    def test_successful_exit_cooldown_before_new_momentum(self):
        rows = scenario(end=9)
        rows += [cancel(6.8, 'touch'), insert(6.8, 'new-touch', 'A', 100, 109),
                 insert(7.0, 'new-flow', 'B', 1, 110, 'F')]
        _, sends, _, _, _ = self.run_fixture(sorted(rows, key=lambda row: row[0]))
        self.assertEqual([t for t, _, _ in sends], [5_000_000, 6_100_000, 7_200_000, 8_300_000])
        self.assertGreaterEqual(sends[2][0] - 6_105_000, 1_000_000)

    def test_repeated_timestamps_and_dense_callbacks_do_not_duplicate_intentions(self):
        rows = scenario()
        rows += [cancel(5.1, 'absent') for _ in range(10)]
        rows += [cancel(5.1 + i / 1_000_000, 'absent') for i in range(1, 5001)]
        _, sends, _, observations, _ = self.run_fixture(sorted(rows, key=lambda row: row[0]))
        self.assertEqual([t for t, _, _ in sends], [5_000_000, 6_100_000])
        self.assertTrue(all(len(o[4]) <= 52 for o in observations))

    def test_empty_book_defers_exit_until_opposite_touch_returns(self):
        rows = scenario(end=7)
        rows += [cancel(6.05, 'bid'), insert(6.55, 'refill', 'B', 100, 98)]
        strategy, sends, _, _, _ = self.run_fixture(sorted(rows, key=lambda row: row[0]))
        self.assertEqual([t for t, _, _ in sends], [5_000_000, 6_600_000])
        self.assertEqual(strategy.core.inventory, 0)

    def test_eof_entry_drains_without_private_flatten_chain(self):
        strategy, sends, updates, _, engine = self.run_fixture(scenario(end=5.0))
        self.assertEqual(len(sends), 1)
        self.assertEqual(strategy.core.inventory, 1)
        self.assertEqual(engine.current_ts_us, 5_005_000)
        self.assertEqual(updates[-1].status, OrderStatus.FILLED)

    def test_eof_exit_drains_to_flat(self):
        strategy, sends, _, _, engine = self.run_fixture(scenario(end=6.1))
        self.assertEqual(len(sends), 2)
        self.assertEqual(strategy.core.inventory, 0)
        self.assertEqual(engine.current_ts_us, 6_105_000)

    def test_suffix_changes_do_not_change_prefix_decisions(self):
        prefix = scenario(end=6.1)
        one = self.run_fixture(prefix + [insert(7, 'future', 'B', 50, 98)])
        two = self.run_fixture(prefix + [insert(7, 'future', 'A', 50, 1)])
        self.assertEqual(one[1:3], two[1:3])
        self.assertEqual([row for row in one[3] if row[0] < 7_000_000],
                         [row for row in two[3] if row[0] < 7_000_000])
        one = self.run_fixture(prefix + [insert(7, 'future', 'B', 50, 98)], end_us=6_300_000)
        two = self.run_fixture(prefix + [insert(7, 'future', 'A', 50, 1)], end_us=6_300_000)
        self.assertEqual(one[1:4], two[1:4])
        self.assertEqual((one[0].core.cash, one[0].core.inventory),
                         (two[0].core.cash, two[0].core.inventory))

    def test_cold_start_book_prefix_does_not_warm_signal_or_leak_trades(self):
        strategy, sends, _, observations, _ = self.run_fixture(scenario(end=8), start_us=4_000_000)
        self.assertEqual(sends, [])
        self.assertEqual(observations[0][0], 4_000_000)
        self.assertEqual(strategy.core.inventory, 0)

    def test_long_sparse_history_has_bounded_samples(self):
        rows = scenario(end=100, flow_direction=0)
        strategy, sends, _, _, _ = self.run_fixture(rows)
        self.assertEqual(sends, [])
        self.assertLessEqual(len(strategy.samples), 52)
        sparse = [row for row in rows if row[0] < 1 or row[0] > 95]
        _, sends, _, _, _ = self.run_fixture(sparse)
        self.assertEqual(sends, [])

    def test_invalid_risk_and_timing_parameters_are_rejected(self):
        for parameters in ({'position_limit': 21}, {'quantity': 0}, {'quantity': 21},
                           {'sample_us': 1}, {'cooldown_us': 999999}, {'hold_us': 999999}):
            with self.subTest(parameters=parameters), self.assertRaises(ValueError):
                self.strategy(**parameters)

    def test_cap_twenty_and_one_pending_order_under_large_callback_batch(self):
        strategy, sends, _, _, _ = self.run_fixture(scenario(), parameters={'quantity': 20})
        self.assertEqual([r.quantity for _, _, r in sends], [20, 20])
        self.assertEqual(strategy.core.filled_volume, 40)
        self.assertEqual(strategy.core.inventory, 0)

    def test_old_flow_expires_and_user_fills_do_not_refresh_it(self):
        rows = scenario(end=13)
        rows += [cancel(11.05, 'touch'), insert(11.05, 'late-touch', 'A', 100, 109)]
        strategy, sends, _, _, _ = self.run_fixture(sorted(rows, key=lambda row: row[0]))
        self.assertEqual(len(sends), 2)
        self.assertEqual(strategy.signed_volume, 1)


if __name__ == '__main__':
    unittest.main()
