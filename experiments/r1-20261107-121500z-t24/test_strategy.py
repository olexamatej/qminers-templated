"""Controlled actual-engine fixtures; never open the economic tape."""

import ast
import csv
import hashlib
from pathlib import Path
import random
import tempfile
import unittest
from unittest.mock import patch

from simulator.main import load_strategy_from_file
from simulator.models import OrderStatus, OrderType, Side
from simulator.simulator import ExchangeSimulator, SimulationConfig


HERE = Path(__file__).resolve().parent
CORE_HASH = '2a65166f0703b90020ad7c8f8e2b1c50159baf5b7f426c532357ff786878e735'


def book(us=0, mid=100, quantity=100, tag='base', spread=2):
    return [
        [us, 'Insert', tag + 'b', 'B', quantity, mid - 1, 'G'],
        [us, 'Insert', tag + 'a', 'A', quantity, mid - 1 + spread, 'G'],
    ]


def pulse(us):
    return [us, 'Cancel', 'absent', '', '', '', '']


def move(us, mid, old='base', new='move', quantity=100, spread=2):
    return [[us, 'Cancel', old + side, '', '', '', ''] for side in ('b', 'a')] + book(
        us, mid, quantity, new, spread)


class ReversalChecks(unittest.TestCase):
    def run_fixture(self, rows, params=None, reject_first=False, start_us=None, end_us=None):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        tape, ledger = root / 'synthetic.csv', root / 'trades.csv'
        with tape.open('w', newline='') as stream:
            writer = csv.writer(stream)
            writer.writerow(['Time', 'Operation', 'OrderId', 'Side', 'Volume', 'Price', 'Lifespan'])
            for us, *row in rows:
                writer.writerow([f'{us // 1_000_000}.{us % 1_000_000:06d}', *row])
        strategy = load_strategy_from_file(HERE / 'strategy.py', parameters=params)
        sent, updates, observations = [], [], []
        in_private = False
        send = strategy.send_order
        public = strategy.on_order_book_change
        private = strategy.on_private_order_update

        def check_risk():
            core = strategy.core
            self.assertLessEqual(len(core.orders), 1)
            self.assertLessEqual(core.inventory + core.reserved(Side.BUY), core.position_limit)
            self.assertGreaterEqual(core.inventory - core.reserved(Side.SELL), -core.position_limit)

        def record_send(request):
            self.assertFalse(in_private, 'private callback sent an action')
            self.assertFalse(strategy.core.orders, 'overlapping intentions')
            self.assertEqual(request.order_type, OrderType.IOC)
            order_id = send(request)
            sent.append((strategy.now_us(), order_id, request))
            return order_id

        def record_public(snapshot, trades):
            public(snapshot, trades)
            check_risk()
            observations.append((snapshot.timestamp_us, strategy.mid2_sum, strategy.valid_samples,
                                 strategy.core.inventory, strategy.core.cash, len(strategy.samples)))

        def record_private(event):
            nonlocal in_private
            in_private = True
            try:
                private(event)
            finally:
                in_private = False
            check_risk()
            updates.append((event, strategy.core.inventory, strategy.core.cash))

        strategy.send_order = record_send
        strategy.on_order_book_change = record_public
        strategy.on_private_order_update = record_private
        engine = ExchangeSimulator(strategy, SimulationConfig(
            order_accept_delay_ms=5, public_depth=20, max_position=100,
            max_potential_position=1000, position_breach_penalty_per_second=10000,
            trade_log_path=ledger,
        ))
        if reject_first:
            # Reach the real engine rejection notification while keeping all
            # configured engine/risk settings frozen. No natural reject is
            # reachable for this flat, one-intention, <=20-lot policy.
            real_check = engine._exceeds_position_limit
            checks = 0

            def injected_rejection(side, quantity):
                nonlocal checks
                checks += 1
                return checks == 1 or real_check(side, quantity)

            with patch.object(engine, '_exceeds_position_limit', injected_rejection):
                result = engine.run(tape, start_us=start_us, end_us=end_us)
        else:
            result = engine.run(tape, start_us=start_us, end_us=end_us)

        cash = inventory = volume = matches = 0
        with ledger.open(newline='') as stream:
            for trade in csv.DictReader(stream):
                if trade['taker_owner'] != 'user' and trade['maker_owner'] != 'user':
                    continue
                self.assertEqual(trade['taker_owner'], 'user')
                self.assertEqual(trade['maker_owner'], 'market')
                sign = 1 if trade['taker_side'] == 'B' else -1
                quantity, price = int(trade['quantity']), int(trade['price'])
                cash -= sign * quantity * price
                inventory += sign * quantity
                volume += quantity
                matches += 1
        core = strategy.core
        self.assertEqual((core.cash, core.inventory, core.filled_volume, core.fill_events),
                         (cash, inventory, volume, matches))
        self.assertEqual((result.cash, result.inventory, result.traded_volume), (cash, inventory, volume))
        self.assertEqual(result.breach_penalty, 0)
        expected_cash = expected_inventory = 0
        requests = {order_id: request for _, order_id, request in sent}
        for event, actual_inventory, actual_cash in updates:
            if event.filled_quantity:
                sign = 1 if requests[event.order_id].side == Side.BUY else -1
                expected_inventory += sign * event.filled_quantity
                expected_cash -= sign * event.filled_quantity * event.fill_price
            self.assertEqual((actual_inventory, actual_cash), (expected_inventory, expected_cash))
        self.assertFalse(core.orders)
        self.assertFalse(engine._pending)
        return strategy, engine, sent, updates, observations

    def test_exact_core_single_subclass_defaults_and_loader(self):
        source = (HERE / 'strategy.py').read_bytes()
        core = (HERE.parent / 'r1-20261107-121500z-d08/order_core.py').read_bytes()
        self.assertEqual(hashlib.sha256(core).hexdigest(), CORE_HASH)
        self.assertTrue(source.startswith(core))
        tree = ast.parse(source)
        classes = [node for node in tree.body if isinstance(node, ast.ClassDef)
                   and any(isinstance(base, ast.Name) and base.id == 'BaseStrategy' for base in node.bases)]
        self.assertEqual([node.name for node in classes], ['TakerReversalStrategy'])
        s = load_strategy_from_file(HERE / 'strategy.py')
        self.assertEqual((s.quantity, s.core.position_limit, s.hold_us, s.cooldown_us),
                         (1, 20, 1_000_000, 1_000_000))
        self.assertLess(len(source), 1024 * 1024)

    def test_exact_threshold_both_directions_at_warmup_boundary(self):
        for mid, side, price in ((102, Side.SELL, 101), (98, Side.BUY, 99)):
            with self.subTest(mid=mid):
                s, engine, sent, updates, _ = self.run_fixture(book() + move(60_000_000, mid))
                self.assertEqual([(t, r.side, r.quantity, r.price) for t, _, r in sent],
                                 [(60_000_000, side, 1, price)])
                self.assertEqual(updates[-1][0].timestamp_us, 60_005_000)
                self.assertEqual(abs(s.core.inventory), 1)
                self.assertEqual(engine.current_ts_us, 60_005_000)

    def test_subthreshold_and_warmup_never_enter(self):
        for us, mid in ((59_999_999, 110), (60_000_000, 101)):
            with self.subTest(us=us, mid=mid):
                _, _, sent, _, _ = self.run_fixture(book() + move(us, mid))
                self.assertEqual(sent, [])

    def test_spread_filter_blocks_entry(self):
        _, _, sent, _, _ = self.run_fixture(book() + move(60_000_000, 104, spread=3))
        self.assertEqual(sent, [])

    def test_hold_from_fill_not_send_and_pending_intention_blocks_duplicates(self):
        rows = book() + move(60_000_000, 104)
        rows += [pulse(t) for t in (60_000_001, 60_004_999, 60_005_000, 61_000_000,
                                    61_004_999, 61_005_000, 61_005_001)]
        s, _, sent, _, _ = self.run_fixture(rows)
        self.assertEqual([(t, r.side, r.quantity, r.price) for t, _, r in sent],
                         [(60_000_000, Side.SELL, 1, 103), (61_005_000, Side.BUY, 1, 105)])
        self.assertEqual((s.core.inventory, s.core.cash), (0, -2))

    def test_cooldown_from_flat_fill_blocks_then_allows_at_exact_boundary(self):
        rows = book() + move(60_000_000, 104) + [pulse(61_005_000)]
        rows += move(62_009_999, 108, old='move', new='later') + [pulse(62_010_000)]
        _, _, sent, _, _ = self.run_fixture(rows)
        self.assertEqual([t for t, _, _ in sent], [60_000_000, 61_005_000, 62_010_000])

    def test_exit_ignores_entry_spread_limit(self):
        rows = book() + move(60_000_000, 104)
        rows += [[61_000_000, 'Cancel', 'movea', '', '', '', ''],
                 [61_000_000, 'Insert', 'wide', 'A', 100, 120, 'G'], pulse(61_005_000)]
        s, _, sent, _, _ = self.run_fixture(rows)
        self.assertEqual(sent[-1][2].price, 120)
        self.assertEqual(s.core.inventory, 0)

    def test_empty_book_suppresses_entry_and_records_missing_samples(self):
        rows = book() + [[59_000_000, 'Cancel', 'basea', '', '', '', ''], pulse(60_000_000)]
        s, _, sent, _, _ = self.run_fixture(rows)
        self.assertEqual(sent, [])
        self.assertEqual(s.valid_samples, 590)
        self.assertEqual(len(s.samples), 600)

    def test_empty_exit_touch_waits_without_dropping_inventory(self):
        rows = book() + move(60_000_000, 104)
        rows += [[61_000_000, 'Cancel', 'movea', '', '', '', ''], pulse(61_005_000),
                 [61_100_000, 'Insert', 'restored', 'A', 100, 105, 'G']]
        s, _, sent, _, _ = self.run_fixture(rows)
        self.assertEqual([t for t, _, _ in sent], [60_000_000, 61_100_000])
        self.assertEqual(s.core.inventory, 0)

    def test_unfilled_ioc_releases_reservation_and_observes_cooldown(self):
        rows = book() + move(60_000_000, 104)
        rows += [[60_001_000, 'Cancel', 'moveb', '', '', '', ''],
                 [60_002_000, 'Insert', 'lower', 'B', 100, 102, 'G'],
                 [60_002_000, 'Cancel', 'movea', '', '', '', ''],
                 [60_002_000, 'Insert', 'lowerask', 'A', 100, 104, 'G'],
                 pulse(60_005_000), pulse(61_004_999), pulse(61_005_000)]
        s, _, sent, updates, _ = self.run_fixture(rows)
        self.assertEqual([t for t, _, _ in sent], [60_000_000, 61_005_000])
        self.assertEqual(updates[1][0].status, OrderStatus.CANCELED)
        self.assertEqual(s.core.inventory, -1)

    def test_real_rejection_notification_releases_then_retries(self):
        rows = book() + move(60_000_000, 104)
        rows += [pulse(60_005_000), pulse(61_004_999), pulse(61_005_000)]
        s, _, sent, updates, _ = self.run_fixture(rows, reject_first=True)
        self.assertEqual(updates[0][0].status, OrderStatus.REJECTED)
        self.assertEqual(s.core.send_rejections, 1)
        self.assertEqual([t for t, _, _ in sent], [60_000_000, 61_005_000])
        self.assertEqual(s.core.inventory, -1)

    def test_partial_entry_and_exit_retry_only_actual_residual(self):
        # Quantity 3 is a technical fixture, not a second economic candidate.
        rows = book() + move(60_000_000, 104, quantity=2)
        rows += [[61_000_000, 'Cancel', 'movea', '', '', '', ''],
                 [61_000_000, 'Insert', 'small', 'A', 1, 105, 'G'], pulse(61_005_000),
                 pulse(61_010_000), [61_011_000, 'Insert', 'retry', 'A', 1, 105, 'G']]
        s, _, sent, updates, _ = self.run_fixture(rows, params={'quantity': 3})
        self.assertEqual([r.quantity for _, _, r in sent], [3, 2, 1])
        self.assertEqual([t for t, _, _ in sent], [60_000_000, 61_005_000, 61_011_000])
        self.assertEqual(sum(e.status == OrderStatus.PARTIALLY_FILLED for e, _, _ in updates), 2)
        self.assertEqual((s.core.inventory, s.core.cash), (0, -4))

    def test_failed_exit_retries_publicly_without_restart_of_hold(self):
        rows = book() + move(60_000_000, 104) + [pulse(61_005_000)]
        rows += [[61_006_000, 'Cancel', 'movea', '', '', '', ''],
                 [61_007_000, 'Insert', 'higher', 'A', 100, 106, 'G'], pulse(61_010_000)]
        s, _, sent, _, _ = self.run_fixture(rows)
        self.assertEqual([t for t, _, _ in sent], [60_000_000, 61_005_000, 61_010_000])
        self.assertEqual(sent[-1][2].price, 106)
        self.assertEqual(s.core.inventory, 0)

    def test_eof_during_hold_keeps_position_for_engine_valuation(self):
        s, engine, sent, _, _ = self.run_fixture(book() + move(60_000_000, 104) + [pulse(60_500_000)])
        self.assertEqual(len(sent), 1)
        self.assertEqual((s.core.inventory, s.core.cash), (-1, 103))
        self.assertEqual(engine.current_ts_us, 60_500_000)

    def test_long_position_flattens_at_bid_after_fill_hold(self):
        rows = book() + move(60_000_000, 96) + [pulse(61_004_999), pulse(61_005_000)]
        s, _, sent, _, _ = self.run_fixture(rows)
        self.assertEqual([(t, r.side, r.price) for t, _, r in sent],
                         [(60_000_000, Side.BUY, 97), (61_005_000, Side.SELL, 95)])
        self.assertEqual((s.core.inventory, s.core.cash), (0, -2))

    def test_eof_failed_flatten_preserves_residual_and_no_private_send_chain(self):
        rows = book() + move(60_000_000, 104)
        rows += [pulse(61_005_000), [61_006_000, 'Cancel', 'movea', '', '', '', '']]
        s, engine, sent, updates, _ = self.run_fixture(rows)
        self.assertEqual(len(sent), 2)
        self.assertEqual(updates[-1][0].status, OrderStatus.CANCELED)
        self.assertEqual(s.core.inventory, -1)
        self.assertEqual(engine.current_ts_us, 61_010_000)

    def test_all_missing_past_samples_are_not_backfilled_from_current_book(self):
        rows = [pulse(0)] + book(60_000_000, mid=110)
        s, _, sent, _, _ = self.run_fixture(rows)
        self.assertEqual((s.valid_samples, s.mid2_sum), (0, 0))
        self.assertEqual(sent, [])

    def test_irregular_cold_start_requires_full_elapsed_warmup(self):
        rows = book(8661) + move(60_008_660, 104) + [pulse(60_008_661)]
        _, _, sent, _, _ = self.run_fixture(rows)
        self.assertEqual([t for t, _, _ in sent], [60_008_661])

    def test_cold_start_uses_market_prefix_but_no_feature_history(self):
        rows = book() + [pulse(60_000_000)] + move(60_100_000, 104) + [pulse(120_000_000)]
        _, _, sent, _, observations = self.run_fixture(rows, start_us=60_000_000)
        self.assertEqual(sent, [])
        self.assertEqual(observations[0][0:3], (60_000_000, 0, 0))

    def test_future_suffix_cannot_change_prefix_decisions(self):
        prefix = book() + move(60_000_000, 104) + [pulse(61_005_000)]
        results = []
        for mid in (80, 140):
            _, _, sent, updates, observations = self.run_fixture(
                prefix + move(62_000_000, mid, old='move', new='future'))
            results.append(([(t, r.model_dump()) for t, _, r in sent if t <= 61_005_000],
                            [(e.model_dump(), i, c) for e, i, c in updates if e.timestamp_us <= 61_010_000],
                            [o for o in observations if o[0] <= 61_005_000]))
        self.assertEqual(results[0], results[1])

    def test_same_timestamp_current_rows_are_excluded_from_mean(self):
        rows = book() + move(60_000_000, 102)
        rows += move(60_000_000, 110, old='move', new='same')
        _, _, sent, _, observations = self.run_fixture(rows)
        self.assertEqual(len(sent), 1)
        self.assertTrue(all((total, count) == (120000, 600)
                            for us, total, count, *_ in observations if us == 60_000_000))

    def test_long_gap_retains_only_trailing_600_samples(self):
        s, _, sent, _, _ = self.run_fixture(book() + [pulse(3_600_000_000)])
        self.assertEqual(sent, [])
        self.assertEqual((len(s.samples), s.valid_samples, s.mid2_sum), (600, 600, 120000))
        self.assertEqual(s.samples[0][0], 3_540_000_000)

    def test_reference_asof_mean_and_expiration_on_irregular_callbacks(self):
        rows = book() + move(17_250_000, 110)
        rows += move(35_550_000, 90, old='move', new='third')
        rows += [pulse(60_075_000), pulse(77_350_000), pulse(95_675_000)]
        _, _, _, _, observations = self.run_fixture(rows, params={'deviation_ticks': 1000})
        for us in (60_075_000, 77_350_000, 95_675_000):
            total, count = next((total, count) for t, total, count, *_ in observations if t == us)
            grid = range(((us - 60_000_000 + 99_999) // 100_000) * 100_000, us, 100_000)
            expected = [200 if t < 17_250_000 else 220 if t < 35_550_000 else 180 for t in grid]
            self.assertEqual((total, count), (sum(expected), len(expected)))

    def test_seeded_histories_bound_risk_and_reconcile_every_private_account(self):
        for seed in (11, 23, 47, 101):
            with self.subTest(seed=seed):
                rng = random.Random(seed)
                rows = book()
                old = 'base'
                for index in range(80):
                    tag = f'g{index}'
                    us = 60_000_000 + index * 1_010_000
                    rows += move(us, rng.choice((90, 100, 110)), old, tag, rng.randint(1, 5))
                    rows += [pulse(us + 1000), pulse(us + 5000), pulse(us + 1_005_000)]
                    old = tag
                s, _, sent, _, observations = self.run_fixture(rows)
                self.assertGreater(len(sent), 10)
                self.assertTrue(all(r.quantity == 1 for _, _, r in sent))
                self.assertTrue(all(abs(o[3]) <= 1 and o[5] <= 600 for o in observations))
                self.assertLessEqual(abs(s.core.inventory), 1)

    def test_invalid_risk_and_timing_parameters_fail_before_trading(self):
        for params in ({'position_limit': 21}, {'quantity': 0}, {'quantity': 21},
                       {'cooldown_us': 999999}, {'warmup_us': 59_000_000},
                       {'sample_us': 0}, {'hold_us': 0}, {'deviation_ticks': 0}):
            with self.subTest(params=params), self.assertRaises(ValueError):
                load_strategy_from_file(HERE / 'strategy.py', parameters=params)


if __name__ == '__main__':
    unittest.main()
