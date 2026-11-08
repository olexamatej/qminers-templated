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


class RandomizedMakerChecks(unittest.TestCase):
    def strategy(self, **params):
        return load_strategy_from_file(SOURCE, parameters={'buy_probability': 1, 'sell_probability': 1, **params})

    def run_fixture(self, rows, *, params=None, start_us=10000, end_us=None):
        strategy = self.strategy(**(params or {}))
        actions, private, observations = [], [], []
        sent = {}
        public_active = False
        strategy.test_decisions = []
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
                strategy.test_decisions.append((snapshot.timestamp_us, strategy.refresh_count,
                    tuple(strategy.side_eligible[side] for side in (Side.BUY, Side.SELL)),
                    tuple(strategy.rng_state[side] for side in (Side.BUY, Side.SELL))))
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

    def test_exact_core_prefix_and_single_standalone_subclass(self):
        source = SOURCE.read_bytes()
        core = source.split(b'\n\nfrom simulator.models import OrderBookSnapshot, OrderType, Trade')[0]
        self.assertEqual(hashlib.sha256(core).hexdigest(), CORE_SHA256)
        tree = ast.parse(source)
        subclasses = [node.name for node in tree.body if isinstance(node, ast.ClassDef)
                      and any(isinstance(base, ast.Name) and base.id == 'BaseStrategy' for base in node.bases)]
        self.assertEqual(subclasses, ['RandomizedMakerStrategy'])
        self.assertLess(len(source), 1024 * 1024)
        strategy = self.strategy()
        self.assertEqual((strategy.quantity, strategy.core.position_limit, strategy.quote_offset,
                          strategy.refresh_us), (1, 20, 0, 100000))
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                self.assertIn(node.module, ('simulator.models', 'simulator.strategy'))
        self.assertTrue(any(isinstance(node, ast.ImportFrom) and node.module == 'simulator.models'
                            and any(alias.name == 'OrderType' for alias in node.names)
                            for node in ast.walk(tree)))

    def test_market_only_aggregation_ignores_user_touch(self):
        strategy = self.strategy()
        views = [BookOrderView('own', Side.BUY, 105, 20, 'user'),
                 BookOrderView('b1', Side.BUY, 100, 1, 'market'),
                 BookOrderView('b2', Side.BUY, 100, 2, 'market'),
                 BookOrderView('b3', Side.BUY, 99, 4, 'market')]
        self.assertEqual(strategy.market_touch(views, Side.BUY), 100)
        self.assertIsNone(strategy.market_touch(views[:1], Side.BUY))
        self.assertEqual(strategy.market_touch(views[1:], Side.SELL), 99)

    def test_one_quote_per_side_no_repeated_pending_sends_or_unchanged_churn(self):
        _, _, actions, _, _ = self.run_fixture(PREFIX + [tick(t) for t in
            (.010, .011, .012, .014, .015, .016, .110, .210)], params={'refresh_us': 0})
        self.assertEqual([(a[0], a[1], a[3], a[4]) for a in actions],
                         [('send', 10000, Side.BUY, 100), ('send', 10000, Side.SELL, 110)])

    def test_default_refresh_and_replace_only_after_cancel_confirmation(self):
        rows = PREFIX + [[.002, 'Insert', 'bid2', 'B', 1, 99, 'G'], tick(.010),
                         [.020, 'Cancel', 'bid', '', '', '', ''], tick(.109999),
                         tick(.110), tick(.111), tick(.114999), tick(.115), tick(.210)]
        _, _, actions, private, _ = self.run_fixture(rows)
        buy_actions = [(a[0], a[1], a[4]) for a in actions if a[3] == Side.BUY]
        self.assertEqual(buy_actions, [('send', 10000, 100), ('cancel', 110000, 100),
                                      ('send', 210000, 99)])
        self.assertIn((OrderStatus.CANCELED, 115000), [(e.status, e.timestamp_us) for e in private])

    def test_partial_fill_while_cancel_pending_and_eof_confirmation(self):
        strategy, engine, actions, private, observations = self.run_fixture(PREFIX + [tick(.010),
            [.020, 'Cancel', 'bid', '', '', '', ''],
            [.022, 'Insert', 'sell', 'A', 2, 100, 'F']], params={'quantity': 4})
        buy_id = actions[0][2]
        updates = [e for e in private if e.order_id == buy_id]
        self.assertEqual([e.status for e in updates],
                         [OrderStatus.ACCEPTED, OrderStatus.PARTIALLY_FILLED, OrderStatus.CANCELED])
        self.assertEqual((updates[1].filled_quantity, updates[1].remaining_quantity), (2, 2))
        self.assertIn((buy_id, Side.BUY, 2, True), observations[-1][1])
        self.assertEqual((strategy.core.inventory, strategy.core.cash), (2, -200))
        self.assertEqual((engine.last_event_us, engine.current_ts_us), (22000, 25000))
        self.assertEqual(len(actions), 3)

    def test_full_fill_beats_cancel_and_late_rejection(self):
        strategy, _, actions, private, _ = self.run_fixture(PREFIX + [tick(.010),
            [.020, 'Cancel', 'bid', '', '', '', ''],
            [.022, 'Insert', 'sell', 'A', 1, 100, 'F']])
        buy_id = actions[0][2]
        self.assertEqual([e.status for e in private if e.order_id == buy_id],
                         [OrderStatus.ACCEPTED, OrderStatus.FILLED, OrderStatus.REJECTED])
        self.assertEqual(strategy.core.action_rejections, 1)
        self.assertEqual((strategy.core.inventory, strategy.core.cash), (1, -100))

    def test_cancel_due_at_same_timestamp_precedes_market_fill(self):
        strategy, _, _, _, _ = self.run_fixture(PREFIX + [tick(.010),
            [.020, 'Cancel', 'bid', '', '', '', ''],
            [.025, 'Insert', 'sell', 'A', 1, 100, 'F']])
        self.assertEqual(strategy.core.filled_volume, 0)

    def test_pending_send_then_empty_side_cancels_once_before_acceptance(self):
        strategy, engine, actions, private, _ = self.run_fixture(PREFIX + [tick(.010),
            [.011, 'Cancel', 'bid', '', '', '', ''], tick(.012), tick(.013)])
        self.assertEqual([(a[0], a[1]) for a in actions],
                         [('send', 10000), ('send', 10000), ('cancel', 11000)])
        self.assertEqual(engine.current_ts_us, 16000)
        self.assertEqual(strategy.core.reserved(Side.BUY), 0)
        self.assertEqual(private[-1].status, OrderStatus.CANCELED)

    def test_eof_drains_pending_send_and_cancel_without_private_actions(self):
        strategy, engine, actions, private, observations = self.run_fixture(PREFIX + [tick(.010),
            [.012, 'Insert', 'sweep', 'A', 1, 100, 'F']])
        # The market IOC consumes the prefix bid before our send activates.
        # Empty-side cancellation is queued and both actions drain at EOF.
        self.assertEqual(len(observations), 2)
        self.assertEqual(engine.current_ts_us, 17000)
        self.assertEqual(len(actions), 3)
        self.assertEqual(strategy.core.inventory, 0)
        self.assertTrue(all(e.timestamp_us >= 15000 for e in private))

    def test_eof_activation_fills_new_crossing_market_without_public_resend(self):
        rows = PREFIX + [tick(.010), [.012, 'Cancel', 'bid', '', '', '', ''],
                        [.013, 'Insert', 'newask', 'A', 2, 100, 'G']]
        strategy, engine, actions, private, observations = self.run_fixture(rows)
        self.assertEqual((strategy.core.inventory, strategy.core.cash), (1, -100))
        self.assertEqual(engine.current_ts_us, 17000)
        self.assertEqual(len(observations), 3)
        self.assertEqual(len(actions), 3)
        self.assertIn(OrderStatus.FILLED, [e.status for e in private])

    def test_flat_cold_start_ignores_prefix_trades_and_excluded_suffix(self):
        rows = PREFIX + [[.002, 'Insert', 'history', 'B', 1, 110, 'F'], tick(.010),
                         [.020, 'Insert', 'excluded', 'A', 20, 1, 'G']]
        strategy, engine, _, _, observations = self.run_fixture(rows, end_us=10001)
        self.assertEqual((strategy.core.inventory, strategy.core.cash), (0, 0))
        self.assertEqual(len(observations), 1)
        self.assertEqual(engine.last_event_us, 10000)

    def test_cap_blocks_new_same_side_after_inventory_reaches_limit(self):
        rows = PREFIX + [tick(.010), [.020, 'Cancel', 'bid', '', '', '', ''],
                         [.022, 'Insert', 'sell', 'A', 20, 100, 'F'],
                         [.030, 'Insert', 'newbid', 'B', 5, 99, 'G'], tick(.110), tick(.210)]
        strategy, _, actions, _, _ = self.run_fixture(rows, params={'quantity': 20})
        self.assertEqual(strategy.core.inventory, 20)
        self.assertEqual(sum(a[0] == 'send' and a[3] == Side.BUY for a in actions), 1)
        self.assertEqual(strategy.core.capacity(Side.BUY), 0)

    def test_sell_fill_direction_and_outward_offset(self):
        strategy, _, actions, _, _ = self.run_fixture(PREFIX + [tick(.010),
            [.020, 'Insert', 'buyer', 'B', 3, 112, 'F']], params={'quote_offset': 2})
        self.assertEqual([(a[3], a[4]) for a in actions if a[0] == 'send'],
                         [(Side.BUY, 98), (Side.SELL, 112)])
        self.assertEqual((strategy.core.inventory, strategy.core.cash), (-1, 112))

    def test_empty_book_and_nonpositive_offset_target_skip_safely(self):
        strategy, _, actions, _, _ = self.run_fixture([tick(.010)])
        self.assertEqual((strategy.send_count, len(actions)), (0, 0))
        _, _, actions, _, _ = self.run_fixture(PREFIX + [tick(.010)], params={'quote_offset': 100})
        self.assertEqual([(a[3], a[4]) for a in actions], [(Side.SELL, 210)])

    def test_invalid_risk_and_refresh_parameters(self):
        for params in ({'quantity': 0}, {'position_limit': 21}, {'quantity': 21},
                       {'quote_offset': -1}, {'refresh_us': -1}):
            with self.subTest(params=params), self.assertRaises(ValueError):
                self.strategy(**params)

    def test_seeded_histories_preserve_account_and_bounded_live_state(self):
        for seed in (11, 23, 47, 101):
            with self.subTest(seed=seed):
                rng = random.Random(seed)
                rows = []
                market_ids = []
                for index in range(300):
                    time = index * .003
                    if market_ids and rng.random() < .3:
                        rows.append([time, 'Cancel', rng.choice(market_ids), '', '', '', ''])
                    else:
                        side = rng.choice(('B', 'A'))
                        name = f'm{index}'
                        rows.append([time, 'Insert', name, side, rng.randint(1, 4),
                                     rng.choice((98, 99, 100, 101, 102)),
                                     'F' if rng.random() < .5 else 'G'])
                        market_ids.append(name)
                strategy, _, _, _, _ = self.run_fixture(
                    rows, params={'quantity': 1, 'refresh_us': 10000, 'seed': seed,
                                  'buy_probability': .5, 'sell_probability': .5}, start_us=0)
                self.assertGreater(strategy.core.filled_volume, 0)
                self.assertGreater(strategy.cancel_count, 0)



    def test_real_defaults_and_probability_validation(self):
        strategy = load_strategy_from_file(SOURCE)
        self.assertEqual(strategy.seed, 11)
        self.assertEqual(strategy.probabilities, {Side.BUY: .5, Side.SELL: .5})
        for params in ({'buy_probability': -.1}, {'sell_probability': 1.1},
                       {'buy_probability': float('nan')}, {'seed': -1},
                       {'seed': 4294967296}, {'seed': 11.5}):
            with self.subTest(params=params), self.assertRaises(ValueError):
                self.strategy(**params)

    def test_probability_zero_one_and_independent_side_parameters(self):
        rows = PREFIX + [tick(.010 + i * .1) for i in range(10)]
        for buy, sell in ((0, 0), (1, 1), (0, 1), (1, 0)):
            with self.subTest(buy=buy, sell=sell):
                strategy, _, actions, _, _ = self.run_fixture(rows, params={
                    'buy_probability': buy, 'sell_probability': sell})
                self.assertEqual(strategy.refresh_count, 10)
                for side, probability in ((Side.BUY, buy), (Side.SELL, sell)):
                    self.assertEqual(strategy.opportunity_count[side], 10)
                    self.assertEqual(strategy.eligible_count[side], 10 * probability)
                    self.assertEqual(strategy.missing_touch_count[side], 0)
                    self.assertEqual(sum(a[0] == 'send' and a[3] == side for a in actions),
                                     probability)

    def test_three_seeds_are_repeatable_and_distinct(self):
        rows = PREFIX + [tick(.010 + i * .1) for i in range(100)]
        signatures = []
        for seed in (11, 23, 47):
            repeats = []
            for _ in range(2):
                strategy, _, actions, private, _ = self.run_fixture(rows, params={
                    'seed': seed, 'buy_probability': .5, 'sell_probability': .5})
                repeats.append(([(a[0], a[1], a[3], a[4]) for a in actions],
                    [(e.status, e.timestamp_us, e.filled_quantity, e.remaining_quantity)
                     for e in private], strategy.test_decisions, strategy.core.cash,
                    strategy.core.inventory))
                self.assertEqual(strategy.refresh_count, 100)
                for side in (Side.BUY, Side.SELL):
                    self.assertEqual(strategy.opportunity_count[side], 100)
                    self.assertGreater(strategy.eligible_count[side], 0)
                    self.assertLess(strategy.eligible_count[side], 100)
                    self.assertTrue(0 < strategy.rng_state[side] <= 4294967295)
            self.assertEqual(repeats[0], repeats[1])
            signatures.append(repeats[0])
        self.assertEqual(len({repr(value) for value in signatures}), 3)

    def test_rng_advances_only_at_refresh_not_on_private_or_extra_public_callbacks(self):
        sparse = PREFIX + [tick(.010), tick(.110), tick(.210)]
        dense = PREFIX + [tick(t) for t in (.010, .011, .015, .020, .109999,
                                          .110, .111, .115, .120, .209999, .210)]
        states = []
        for rows in (sparse, dense):
            strategy, _, _, _, _ = self.run_fixture(rows, params={
                'buy_probability': .5, 'sell_probability': .5})
            states.append((strategy.rng_state, strategy.opportunity_count,
                           strategy.eligible_count, strategy.refresh_count))
        self.assertEqual(states[0], states[1])
        self.assertEqual(states[0][-1], 3)

    def test_missing_side_and_pending_state_do_not_shift_random_streams(self):
        times = [.010 + i * .1 for i in range(10)]
        full, _, _, _, _ = self.run_fixture(PREFIX + [tick(t) for t in times], params={
            'buy_probability': .5, 'sell_probability': .5})
        missing, _, actions, _, _ = self.run_fixture(PREFIX[:1] + [tick(t) for t in times], params={
            'buy_probability': .5, 'sell_probability': .5})
        self.assertEqual(full.rng_state, missing.rng_state)
        self.assertEqual(full.eligible_count[Side.BUY], missing.eligible_count[Side.BUY])
        self.assertEqual(missing.opportunity_count[Side.SELL], 0)
        self.assertEqual(missing.eligible_count[Side.SELL], 0)
        self.assertEqual(missing.missing_touch_count[Side.SELL], 10)
        self.assertTrue(all(a[3] == Side.BUY for a in actions))
        for strategy in (full, missing):
            for side in (Side.BUY, Side.SELL):
                self.assertEqual(strategy.opportunity_count[side] +
                                 strategy.missing_touch_count[side], strategy.refresh_count)

    def test_filter_cancel_reserves_until_confirmation_despite_renewed_eligibility(self):
        rows = PREFIX + [tick(t) for t in (.010, .011, .012, .014, .016, .017, .018, .019)]
        strategy, _, actions, private, observations = self.run_fixture(rows, params={
            'refresh_us': 1000, 'buy_probability': .5, 'sell_probability': 0})
        self.assertEqual([(a[0], a[1]) for a in actions],
                         [('send', 10000), ('cancel', 11000), ('send', 19000)])
        buy_id = actions[0][2]
        self.assertIn((buy_id, Side.BUY, 1, True), observations[2][1])
        self.assertIn((OrderStatus.CANCELED, 16000), [(e.status, e.timestamp_us) for e in private])
        self.assertTrue(strategy.test_decisions[2][2][0])
        self.assertEqual(strategy.core.reserved(Side.BUY), 1)
        self.assertEqual(strategy.opportunity_count[Side.BUY], 8)
        self.assertEqual(strategy.eligible_count[Side.BUY], 3)

    def test_filter_pending_cancel_fill_then_late_reject_keeps_account(self):
        rows = PREFIX + [tick(.010), tick(.011), tick(.012),
                        [.0155, 'Insert', 'sell', 'A', 2, 100, 'F'], tick(.019)]
        strategy, _, actions, private, observations = self.run_fixture(rows, params={
            'refresh_us': 1000, 'buy_probability': .5, 'sell_probability': 0})
        buy_id = actions[0][2]
        self.assertIn((buy_id, Side.BUY, 1, True), observations[2][1])
        self.assertEqual([e.status for e in private if e.order_id == buy_id],
                         [OrderStatus.ACCEPTED, OrderStatus.FILLED, OrderStatus.REJECTED])
        self.assertEqual((strategy.core.inventory, strategy.core.cash), (1, -100))
        self.assertEqual(strategy.core.action_rejections, 1)
        self.assertEqual(sum(a[0] == 'send' for a in actions), 1)

    def test_strategy_has_no_new_imports_or_prohibited_access(self):
        tree = ast.parse(SOURCE.read_text())
        forbidden = {'open', 'eval', 'exec', 'getattr', 'type', '__import__'}
        for node in ast.walk(tree):
            self.assertNotIsInstance(node, ast.Import)
            if isinstance(node, ast.ImportFrom):
                self.assertIn(node.module, ('simulator.models', 'simulator.strategy'))
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                self.assertNotIn(node.func.id, forbidden)
            if isinstance(node, ast.Attribute):
                self.assertFalse(node.attr.startswith('__') and node.attr != '__init__')


if __name__ == '__main__':
    unittest.main()
