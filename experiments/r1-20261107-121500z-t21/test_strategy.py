"""Controlled histories against final standalone bytes; no economic tape access."""

import ast
import csv
import hashlib
from pathlib import Path
import random
import tempfile
import unittest

from simulator.main import load_strategy_from_file
from simulator.models import BookOrderView, OrderBookSnapshot, OrderStatus, OrderType, PrivateOrderEvent, Side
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


class TouchImbalanceChecks(unittest.TestCase):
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

    def test_exact_core_standalone_imports_and_defaults(self):
        source = SOURCE.read_bytes()
        core = source.split(b'\n\nfrom simulator.models import OrderBookSnapshot, OrderType, Trade')[0]
        self.assertEqual(hashlib.sha256(core).hexdigest(), CORE_SHA256)
        tree = ast.parse(source)
        subclasses = [node.name for node in tree.body if isinstance(node, ast.ClassDef)
                      and any(isinstance(base, ast.Name) and base.id == 'BaseStrategy' for base in node.bases)]
        self.assertEqual(subclasses, ['TouchImbalanceMakerStrategy'])
        self.assertLess(len(source), 1024 * 1024)
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                self.assertIn(node.module, ('simulator.models', 'simulator.strategy'))
            self.assertNotIsInstance(node, ast.Import)
        strategy = self.strategy()
        self.assertEqual((strategy.quantity, strategy.core.position_limit,
                          strategy.quote_offset, strategy.refresh_us), (1, 20, 0, 100000))
        with self.assertRaises(TypeError):
            self.strategy(threshold=0.1)

    def test_positive_negative_and_ties_at_fixed_zero(self):
        for bid_qty, ask_qty, sides, expected in (
                (3, 1, [Side.BUY], .5), (1, 3, [Side.SELL], -.5),
                (2, 2, [Side.BUY, Side.SELL], 0)):
            with self.subTest(bid=bid_qty, ask=ask_qty):
                strategy, _, actions, _, _ = self.run_fixture([
                    [0, 'Insert', 'b', 'B', bid_qty, 100, 'G'],
                    [.001, 'Insert', 'a', 'A', ask_qty, 110, 'G'], tick(.010)])
                self.assertEqual([a[3] for a in actions], sides)
                self.assertEqual(strategy.last_imbalance, expected)

    def test_aggregation_ignores_user_orders_and_deeper_market_levels(self):
        strategy = self.strategy()
        sent = []
        strategy.now_us = lambda: 10000
        strategy.send_order = lambda request: sent.append(request) or str(len(sent))
        snapshot = OrderBookSnapshot(10000, [
            BookOrderView('ownb', Side.BUY, 105, 1000, 'user'),
            BookOrderView('b1', Side.BUY, 100, 1, 'market'),
            BookOrderView('b2', Side.BUY, 100, 2, 'market'),
            BookOrderView('deepb', Side.BUY, 99, 1000, 'market')], [
            BookOrderView('owna', Side.SELL, 106, 1000, 'user'),
            BookOrderView('sameown', Side.SELL, 110, 1000, 'user'),
            BookOrderView('a1', Side.SELL, 110, 1, 'market'),
            BookOrderView('deepa', Side.SELL, 111, 9999, 'market')])
        strategy.on_order_book_change(snapshot, [])
        self.assertEqual(strategy.last_imbalance, .5)
        self.assertEqual([(r.side, r.price, r.quantity) for r in sent], [(Side.BUY, 100, 1)])

    def test_missing_market_side_disables_both_even_with_user_liquidity(self):
        for missing_side in (Side.BUY, Side.SELL):
            strategy = self.strategy()
            strategy.now_us = lambda: 10000
            strategy.send_order = lambda request: self.fail('Missing side must disable sends')
            bids = [BookOrderView('b', Side.BUY, 100, 1,
                                  'user' if missing_side == Side.BUY else 'market')]
            asks = [BookOrderView('a', Side.SELL, 110, 1,
                                  'user' if missing_side == Side.SELL else 'market')]
            strategy.on_order_book_change(OrderBookSnapshot(10000, bids, asks), [])
            self.assertIsNone(strategy.last_imbalance)
            self.assertEqual(strategy.eligibility_counts['missing_touch'], 1)
        _, _, actions, _, _ = self.run_fixture([tick(.010)])
        self.assertEqual(actions, [])

    def test_unchanged_ties_retain_fifo_no_churn(self):
        strategy, _, actions, _, _ = self.run_fixture(PREFIX + [tick(t) for t in
            (.010, .011, .014, .015, .110, .210)])
        self.assertEqual([(a[0], a[1], a[3], a[4]) for a in actions],
                         [('send', 10000, Side.BUY, 100), ('send', 10000, Side.SELL, 110)])
        self.assertEqual(strategy.eligibility_counts['ties'], 6)
        self.assertEqual(strategy.refresh_count, 3)

    def test_missing_side_cancels_both_before_acceptance_once(self):
        strategy, engine, actions, private, _ = self.run_fixture(PREFIX + [tick(.010),
            [.011, 'Cancel', 'bid', '', '', '', ''], tick(.012), tick(.013)])
        self.assertEqual([(a[0], a[1], a[3]) for a in actions], [
            ('send', 10000, Side.BUY), ('send', 10000, Side.SELL),
            ('cancel', 11000, Side.BUY), ('cancel', 11000, Side.SELL)])
        self.assertEqual(len(strategy.core.orders), 0)
        self.assertEqual(engine.current_ts_us, 16000)
        self.assertEqual([e.status for e in private], [OrderStatus.ACCEPTED,
            OrderStatus.ACCEPTED, OrderStatus.CANCELED, OrderStatus.CANCELED])

    def test_sign_flip_and_recovery_never_replaces_pending_cancel(self):
        rows = [[0, 'Insert', 'bid', 'B', 3, 100, 'G'],
                [.001, 'Insert', 'ask', 'A', 1, 110, 'G'], tick(.010),
                [.011, 'Insert', 'ask_extra', 'A', 4, 110, 'G'],
                [.012, 'Cancel', 'ask_extra', '', '', '', ''], tick(.016), tick(.110)]
        strategy, _, actions, _, observations = self.run_fixture(rows)
        self.assertEqual([(a[0], a[1], a[3]) for a in actions], [
            ('send', 10000, Side.BUY), ('cancel', 11000, Side.BUY),
            ('send', 110000, Side.BUY)])
        first_id = actions[0][2]
        self.assertIn((first_id, Side.BUY, 1, True), observations[2][1])
        counts = strategy.eligibility_counts
        self.assertEqual((counts['callbacks'], counts['positive'], counts['negative']), (5, 4, 1))
        self.assertEqual((counts['buy_eligible_callbacks'], counts['sell_eligible_callbacks']), (4, 1))
        self.assertEqual((strategy.refresh_count, counts['buy_eligible_refreshes'],
                          counts['sell_eligible_refreshes']), (2, 2, 0))
        self.assertEqual((counts['buy_send_requests'], counts['buy_cancel_requests'],
                          counts['sell_send_requests']), (2, 1, 0))

    def test_every_callback_refresh_still_waits_for_pending_cancel_terminal(self):
        rows = [[0, 'Insert', 'bid', 'B', 3, 100, 'G'],
                [.001, 'Insert', 'ask', 'A', 1, 110, 'G'], tick(.010),
                [.011, 'Insert', 'ask_extra', 'A', 4, 110, 'G'],
                [.012, 'Cancel', 'ask_extra', '', '', '', ''], tick(.013), tick(.016), tick(.017)]
        _, _, actions, private, observations = self.run_fixture(rows, params={'refresh_us': 0})
        self.assertEqual([(a[0], a[1], a[3]) for a in actions], [
            ('send', 10000, Side.BUY), ('cancel', 11000, Side.BUY),
            ('send', 11000, Side.SELL), ('cancel', 12000, Side.SELL),
            ('send', 16000, Side.BUY)])
        self.assertIn((actions[0][2], Side.BUY, 1, True), observations[3][1])
        self.assertIn((OrderStatus.CANCELED, 16000), [(e.status, e.timestamp_us) for e in private])

    def test_pending_cancel_blocks_same_side_send_when_other_side_absent(self):
        rows = [[0, 'Insert', 'bid', 'B', 3, 100, 'G'],
                [.001, 'Insert', 'ask', 'A', 1, 110, 'G'], tick(.010),
                [.011, 'Cancel', 'ask', '', '', '', ''],
                [.012, 'Insert', 'newask', 'A', 1, 110, 'G'], tick(.013), tick(.016)]
        _, _, actions, _, observations = self.run_fixture(rows, params={'refresh_us': 0})
        self.assertEqual([(a[0], a[1], a[3]) for a in actions], [
            ('send', 10000, Side.BUY), ('cancel', 11000, Side.BUY),
            ('send', 16000, Side.BUY)])
        self.assertIn((actions[0][2], Side.BUY, 1, True), observations[2][1])

    def test_disallowed_partial_fill_during_cancel_reserves_residual_until_eof(self):
        strategy, engine, actions, private, observations = self.run_fixture(PREFIX + [tick(.010),
            [.020, 'Insert', 'ask_extra', 'A', 3, 110, 'G'],
            [.022, 'Insert', 'sell', 'A', 3, 100, 'F']], params={'quantity': 4})
        buy_id = actions[0][2]
        self.assertEqual([e.status for e in private if e.order_id == buy_id], [
            OrderStatus.ACCEPTED, OrderStatus.PARTIALLY_FILLED, OrderStatus.CANCELED])
        self.assertIn((buy_id, Side.BUY, 2, True), observations[-1][1])
        self.assertEqual((strategy.core.inventory, strategy.core.cash), (2, -200))
        self.assertEqual((engine.last_event_us, engine.current_ts_us), (22000, 27000))

    def test_disallowed_full_fill_beats_cancel_late_rejection_is_nonterminal(self):
        strategy, _, actions, private, _ = self.run_fixture(PREFIX + [tick(.010),
            [.020, 'Insert', 'ask_extra', 'A', 3, 110, 'G'],
            [.022, 'Insert', 'sell', 'A', 2, 100, 'F']])
        buy_id = actions[0][2]
        self.assertEqual([e.status for e in private if e.order_id == buy_id], [
            OrderStatus.ACCEPTED, OrderStatus.FILLED, OrderStatus.REJECTED])
        self.assertEqual((strategy.core.inventory, strategy.core.cash), (1, -100))
        self.assertEqual(strategy.core.action_rejections, 1)

    def test_cancel_due_same_timestamp_precedes_market_fill(self):
        strategy, _, actions, private, _ = self.run_fixture(PREFIX + [tick(.010),
            [.020, 'Insert', 'ask_extra', 'A', 3, 110, 'G'],
            [.025, 'Insert', 'sell', 'A', 2, 100, 'F']])
        self.assertEqual(strategy.core.filled_volume, 0)
        self.assertIn((OrderStatus.CANCELED, 25000), [(e.status, e.timestamp_us) for e in private])

    def test_cancel_rejection_does_not_release_live_order_or_risk(self):
        strategy = self.strategy()
        strategy.now_us = lambda: 10000
        strategy.send_order = lambda request: 'live-buy'
        cancels = []
        strategy.cancel_order = cancels.append
        positive = OrderBookSnapshot(10000,
            [BookOrderView('b', Side.BUY, 100, 3, 'market')],
            [BookOrderView('a', Side.SELL, 110, 1, 'market')])
        negative = OrderBookSnapshot(11000, positive.bids,
            [BookOrderView('a', Side.SELL, 110, 5, 'market')])
        strategy.on_order_book_change(positive, [])
        strategy.on_private_order_update(PrivateOrderEvent(timestamp_us=15000,
            order_id='live-buy', status=OrderStatus.ACCEPTED, remaining_quantity=1))
        strategy.on_order_book_change(negative, [])
        strategy.on_private_order_update(PrivateOrderEvent(timestamp_us=16000,
            order_id='live-buy', status=OrderStatus.REJECTED, message='controlled cancel reject'))
        self.assertEqual(strategy.core.reserved(Side.BUY), 1)
        self.assertFalse(strategy.core.orders['live-buy'].cancel_pending)
        strategy.on_order_book_change(negative, [])
        self.assertEqual(cancels, ['live-buy', 'live-buy'])
        self.assertEqual(strategy.send_count, 1)

    def test_cap_twenty_blocks_new_buy_after_full_inventory(self):
        rows = PREFIX + [tick(.010), [.020, 'Cancel', 'bid', '', '', '', ''],
                [.022, 'Insert', 'sell', 'A', 20, 100, 'F'],
                [.030, 'Insert', 'newbid', 'B', 5, 99, 'G'], tick(.110), tick(.210)]
        strategy, _, actions, _, _ = self.run_fixture(rows, params={'quantity': 20})
        self.assertEqual(strategy.core.inventory, 20)
        self.assertEqual(strategy.core.capacity(Side.BUY), 0)
        self.assertEqual(sum(a[0] == 'send' and a[3] == Side.BUY for a in actions), 1)
        self.assertEqual(strategy.eligibility_counts['buy_capacity_blocked'], 2)

    def test_sell_fill_sign_and_symmetric_cap(self):
        rows = PREFIX + [tick(.010), [.020, 'Cancel', 'ask', '', '', '', ''],
                [.022, 'Insert', 'buy', 'B', 20, 110, 'F'],
                [.030, 'Insert', 'newask', 'A', 5, 111, 'G'], tick(.110), tick(.210)]
        strategy, _, actions, _, _ = self.run_fixture(rows, params={'quantity': 20})
        self.assertEqual((strategy.core.inventory, strategy.core.cash), (-20, 2200))
        self.assertEqual(strategy.core.capacity(Side.SELL), 0)
        self.assertEqual(sum(a[0] == 'send' and a[3] == Side.SELL for a in actions), 1)
        self.assertEqual(strategy.eligibility_counts['sell_capacity_blocked'], 2)

    def test_refresh_price_change_cancels_then_replaces_after_confirmation(self):
        rows = PREFIX + [[.002, 'Insert', 'bid2', 'B', 1, 99, 'G'], tick(.010),
                [.020, 'Cancel', 'bid', '', '', '', ''], tick(.109999),
                tick(.110), tick(.111), tick(.114999), tick(.115), tick(.210)]
        _, _, actions, _, _ = self.run_fixture(rows)
        self.assertEqual([(a[0], a[1], a[4]) for a in actions if a[3] == Side.BUY], [
            ('send', 10000, 100), ('cancel', 110000, 100), ('send', 210000, 99)])

    def test_scale_swap_and_permutation_relationships(self):
        # Exhaustive bounded positive touch sizes; known sign oracle is integer comparison.
        for bid_qty in range(1, 8):
            for ask_qty in range(1, 8):
                outcomes = []
                for b, a in ((bid_qty, ask_qty), (bid_qty * 7, ask_qty * 7),
                             (ask_qty, bid_qty)):
                    strategy = self.strategy()
                    sent = []
                    strategy.now_us = lambda: 10000
                    strategy.send_order = lambda request: sent.append(request) or str(len(sent))
                    strategy.on_order_book_change(OrderBookSnapshot(10000,
                        [BookOrderView('deep', Side.BUY, 99, 999, 'market'),
                         BookOrderView('b', Side.BUY, 100, b, 'market')],
                        [BookOrderView('a', Side.SELL, 110, a, 'market')]), [])
                    self.assertEqual([r.side for r in sent],
                        ([Side.BUY] if b > a else [Side.SELL] if a > b else [Side.BUY, Side.SELL]))
                    outcomes.append(strategy.last_imbalance)
                self.assertEqual(outcomes[0], outcomes[1])
                self.assertEqual(outcomes[0], -outcomes[2])

    def test_counter_shape_and_saturation_without_quote_time_claim(self):
        strategy = self.strategy()
        strategy.now_us = lambda: 10000
        sent = []
        strategy.send_order = lambda request: sent.append(request) or str(len(sent))
        keys = set(strategy.eligibility_counts)
        strategy.eligibility_counts = dict.fromkeys(keys, strategy.counter_limit)
        strategy.send_count = strategy.cancel_count = strategy.refresh_count = strategy.counter_limit
        snapshot = OrderBookSnapshot(10000,
            [BookOrderView('b', Side.BUY, 100, 1, 'market')],
            [BookOrderView('a', Side.SELL, 110, 1, 'market')])
        strategy.on_order_book_change(snapshot, [])
        strategy.cancel_order = lambda order_id: None
        strategy.on_order_book_change(OrderBookSnapshot(10001, [], []), [])
        self.assertEqual(set(strategy.eligibility_counts), keys)
        self.assertTrue(all(v == strategy.counter_limit for v in strategy.eligibility_counts.values()))
        self.assertEqual((strategy.send_count, strategy.cancel_count, strategy.refresh_count),
                         (strategy.counter_limit,) * 3)

    def test_invalid_risk_and_refresh_parameters(self):
        for params in ({'quantity': 0}, {'position_limit': 21}, {'quantity': 21},
                       {'quote_offset': -1}, {'refresh_us': -1}):
            with self.subTest(params=params), self.assertRaises(ValueError):
                self.strategy(**params)

    def test_seeded_engine_histories_reconcile_ledger_and_risk(self):
        for seed in (11, 23, 47, 101):
            with self.subTest(seed=seed):
                rng = random.Random(seed)
                rows, market_ids = [], []
                for index in range(300):
                    time = index * .003
                    if market_ids and rng.random() < .3:
                        rows.append([time, 'Cancel', rng.choice(market_ids), '', '', '', ''])
                    else:
                        side, name = rng.choice(('B', 'A')), f'm{index}'
                        rows.append([time, 'Insert', name, side, rng.randint(1, 4),
                                     rng.choice((98, 99, 100, 101, 102)),
                                     'F' if rng.random() < .5 else 'G'])
                        market_ids.append(name)
                strategy, _, _, _, _ = self.run_fixture(
                    rows, params={'quantity': 3, 'refresh_us': 10000}, start_us=0)
                self.assertGreater(strategy.core.filled_volume, 0)
                self.assertGreater(strategy.cancel_count, 0)
                self.assertEqual(strategy.eligibility_counts['callbacks'], 300)


if __name__ == '__main__':
    unittest.main()
