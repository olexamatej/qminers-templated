"""Differential checks against synthetic Python reference callbacks."""
import math
from pathlib import Path
import unittest
from types import SimpleNamespace

import numpy as np

from simulator.models import BookOrderView, OrderBookSnapshot, OrderStatus, PrivateOrderEvent, Side, Trade
from simulator.strategy import StrategyContext
from simulator.main import load_strategy_from_file
from native_fixture import TIERS, native_strategy as strategy

try:
    from simulator._strategy_native import FeatureState, Predictor, RegressionCallbacks
except ImportError:
    FeatureState = Predictor = RegressionCallbacks = None

try:
    from simulator._trend_native import TrendCallbacks
except ImportError:
    TrendCallbacks = None

def reference(features, powers, coefficients):
    return float(np.prod(np.power(features, powers), axis=1) @ coefficients)


def snapshot(timestamp, mid=100):
    return OrderBookSnapshot(timestamp,
        [BookOrderView('own-bid', Side.BUY, mid, 1, 'user'),
         BookOrderView('bid', Side.BUY, mid-1, 20, 'market')],
        [BookOrderView('own-ask', Side.SELL, mid, 1, 'user'),
         BookOrderView('ask', Side.SELL, mid+1, 20, 'market')])


def trade(timestamp, quantity=10, book_side='ask', taker_owner='market'):
    return Trade(timestamp_us=timestamp, price=101, quantity=quantity,
                 taker_order_id='t', maker_order_id='m', taker_owner=taker_owner,
                 maker_owner='market', book_side=book_side)


@unittest.skipIf(Predictor is None, 'native strategy extension is not built')
class NativePredictorTests(unittest.TestCase):
    def assert_exact(self, predictor, features, powers, coefficients):
        expected = reference(features, powers, coefficients)
        actual = predictor.predict(features, powers, coefficients)
        if math.isnan(expected):
            self.assertTrue(math.isnan(actual))
        else:
            self.assertEqual(actual.hex(), expected.hex())

    def test_all_tiers_match_numpy_bit_for_bit(self):
        rng = np.random.default_rng(1729)
        for tier in TIERS:
            module = strategy(tier).on_order_book_change.__globals__
            powers, coefficients = module['POWERS'], module['COEFFICIENTS']
            predictor = Predictor(powers, coefficients)
            for features in ([0., -0., 0., -0., 0.], [3., -3., 3., -1., 1.],
                             *rng.uniform(-3, 3, (256, 5)).tolist()):
                with self.subTest(tier=tier, features=features):
                    self.assert_exact(predictor, features, powers, coefficients)

    def test_reads_strided_model_mutations_and_replacements(self):
        powers = np.zeros((3, 10), dtype=np.int64)[:, ::2]
        coefficients = np.arange(6, dtype=float)[::2]
        predictor = Predictor(powers, coefficients)
        features = [.25, -.5, 1., 0., 2.]
        self.assert_exact(predictor, features, powers, coefficients)
        powers[1, 0] = 2
        coefficients[1] = -.75
        self.assert_exact(predictor, features, powers, coefficients)
        # Shape changes and object replacements must invalidate all cached data.
        powers = np.array([[1, 1, 0, 0, 0]], dtype=np.int64)
        coefficients = np.array([3.])
        self.assert_exact(predictor, features, powers, coefficients)

    def test_cached_powers_recover_after_an_unsupported_mutation(self):
        powers = np.zeros((3, 5), dtype=np.int64)
        coefficients = np.array([1., 2., 3.])
        predictor = Predictor(powers, coefficients)
        features = [.25, -.5, 1., 0., 2.]
        self.assert_exact(predictor, features, powers, coefficients)
        powers[0, 0], powers[2, 4] = 2, 6
        self.assert_exact(predictor, features, powers, coefficients)
        powers[:] = 0
        self.assert_exact(predictor, features, powers, coefficients)

    def test_reversed_strided_dot_products_are_bit_exact(self):
        rng = np.random.default_rng(31)
        for tier in TIERS:
            module = strategy(tier).on_order_book_change.__globals__
            powers = module['POWERS'][::-1]
            coefficients = module['COEFFICIENTS'][::-1]
            predictor = Predictor(powers, coefficients)
            for features in rng.uniform(-3, 3, (32, 5)).tolist():
                self.assert_exact(predictor, features, powers, coefficients)

    def test_unsupported_models_and_inputs_use_numpy_behavior(self):
        features = [.5, .25, 1., 2., -1.]
        for powers in (np.zeros((253, 5), dtype=np.int64),
                       np.array([[6, 0, 0, 0, 0]], dtype=np.int64),
                       np.array([[-1, 0, 0, 0, 0]], dtype=np.int64),
                       np.array([[.5, 0, 0, 0, 0]]),
                       np.zeros((1, 5), dtype='>i8')):
            coefficients = np.ones(len(powers))
            self.assert_exact(Predictor(powers, coefficients), features, powers, coefficients)
        powers = np.array([[2, 0, 0, 0, 0]], dtype=np.int64)
        coefficients = np.array([2.])
        for features in ([2, 1, 0, 0, 0], [4., 0., 0., 0., 0.],
                         [float('nan'), 0., 0., 0., 0.], [.5, 2**2000, 0, 0, 0]):
            self.assert_exact(Predictor(powers, coefficients), features, powers, coefficients)
        with self.assertRaises(ValueError):
            Predictor(np.zeros((1, 4), dtype=np.int64), coefficients).predict([1.] * 5)

    def test_numpy_error_settings_are_preserved(self):
        features = [1e-300, 0., 0., 0., 0.]
        powers = np.array([[5, 0, 0, 0, 0]], dtype=np.int64)
        predictor = Predictor(powers, np.ones(1))
        with np.errstate(under='raise'):
            with self.assertRaises(FloatingPointError):
                predictor.predict(features)
        # Powers computed for reuse but absent from the model cannot add errors.
        powers[0, 0] = 1
        with np.errstate(under='raise'):
            self.assert_exact(predictor, features, powers, np.ones(1))

    def test_array_subclasses_and_unaligned_storage_use_numpy(self):
        class ShiftPowers(np.ndarray):
            def __array_ufunc__(self, ufunc, method, *inputs, **kwargs):
                inputs = tuple(np.asarray(value) + 1 if value is self else value for value in inputs)
                return getattr(ufunc, method)(*inputs, **kwargs)

        features = [.5, .25, 1., 2., -1.]
        coefficients = np.array([2.])
        powers = np.zeros((1, 5), dtype=np.int64).view(ShiftPowers)
        self.assert_exact(Predictor(powers, coefficients), features, powers, coefficients)
        powers = np.ndarray((1, 5), dtype=np.int64, buffer=bytearray(41), offset=1)
        powers[:] = 0
        powers[0, 0] = 2
        self.assert_exact(Predictor(powers, coefficients), features, powers, coefficients)


@unittest.skipIf(FeatureState is None, 'native strategy extension is not built')
class NativeFeatureTests(unittest.TestCase):
    def test_feature_history_flow_and_missing_quotes_match_python(self):
        original = strategy()
        native = FeatureState()
        rng = np.random.default_rng(42)
        for index in range(2000):
            timestamp = index * 23_017
            book = snapshot(timestamp, 100 + int(rng.integers(-10, 11)))
            trades = [trade(timestamp, int(rng.integers(1, 20)),
                            'bid' if index % 3 else 'ask',
                            'user' if index % 7 == 0 else 'market')] if index % 11 == 0 else []
            if index % 41 == 0:
                book.asks = book.asks[:1]
            if index % 71 == 0:
                book.bids = []
            self.assertEqual(native.features(book, trades), original._features(book, trades))

    def test_large_timestamp_promotion_retains_existing_history(self):
        for timestamps in ((0, 500_000, 1_000_000, 2**70, 2**70+1_000_000),
                           (0, 1_000_000, 1_000_000.5, 2_000_000),
                           (-2**63, -2**63+500_000, -2**63+1_000_000)):
            original, native = strategy(), FeatureState()
            for index, timestamp in enumerate(timestamps):
                book = snapshot(timestamp, 100+index)
                self.assertEqual(native.features(book, []), original._features(book, []))

    def test_huge_trade_quantities_preserve_python_integer_flow(self):
        original, native = strategy(), FeatureState()
        trades = [trade(0, 2**80, 'ask'), trade(0, 2**80-1, 'bid')]
        for timestamp in (0, 1_000_000, 10_000_000):
            book = snapshot(timestamp)
            self.assertEqual(native.features(book, trades), original._features(book, trades))

    def test_top_prices_have_identical_history_and_flow(self):
        full, top = FeatureState(), FeatureState()
        for index in range(500):
            timestamp = index * 31_011
            book = snapshot(timestamp, 100 + index % 17)
            trades = [trade(timestamp)] if index % 13 == 0 else []
            bid_price = book.bids[-1].price
            ask_price = book.asks[-1].price
            if index % 29 == 0:
                book.bids = []
                bid_price = None
            self.assertEqual(top.features_top(timestamp, bid_price, ask_price, trades),
                             full.features(book, trades))

    def test_decreasing_timestamps_keep_python_exp_overflow(self):
        original, native = strategy(), FeatureState()
        book = snapshot(1_000_000_000)
        trades = [trade(1_000_000_000)]
        self.assertEqual(native.features(book, trades), original._features(book, trades))
        for fn in (native.features, original._features):
            with self.assertRaises(OverflowError):
                fn(snapshot(0), [])


@unittest.skipIf(RegressionCallbacks is None, 'native strategy extension is not built')
class NativeCallbackTests(unittest.TestCase):
    def test_top_quote_callback_matches_full_snapshot_for_every_tier(self):
        for tier in TIERS:
            original, accelerated = strategy(tier), strategy(tier)
            callbacks = RegressionCallbacks(accelerated, accelerated.on_order_book_change.__globals__)
            orders = [[], []]
            for item, sent in zip((original, accelerated), orders):
                def submit(request, sent=sent):
                    sent.append(request.model_dump())
                    return str(len(sent))
                item._attach_context(StrategyContext(submit, lambda _: None, lambda *_: None, lambda: 0))
            for index in range(500):
                timestamp = index * 31_011
                book = snapshot(timestamp, 100 + index % 17)
                bid = SimpleNamespace(price=book.bids[-1].price, remaining_quantity=20)
                ask = SimpleNamespace(price=book.asks[-1].price, remaining_quantity=20)
                trades = [trade(timestamp)] if index % 13 == 0 else []
                if index % 29 == 0:
                    book.bids = []
                    bid = None
                original.on_order_book_change(book, trades)
                callbacks.on_top(timestamp, bid, ask, trades)
                self.assertEqual(orders[0], orders[1], tier)
                self.assertEqual(original._orders, accelerated._orders, tier)
                for item, sent in zip((original, accelerated), orders):
                    for order_id in list(item._orders):
                        item.on_private_order_update(PrivateOrderEvent(
                            timestamp_us=timestamp, order_id=order_id,
                            status=OrderStatus.FILLED, filled_quantity=sent[int(order_id)-1]['quantity'],
                            remaining_quantity=0, fill_price=100))
                self.assertEqual(original._inventory, accelerated._inventory, tier)

    def test_orders_private_updates_and_live_globals_match_original(self):
        original, accelerated = strategy(), strategy()
        callbacks = RegressionCallbacks(accelerated, accelerated.on_order_book_change.__globals__)
        orders = [[], []]
        for item, sent in zip((original, accelerated), orders):
            def submit(request, sent=sent):
                sent.append(request.model_dump())
                return str(len(sent))
            item._attach_context(StrategyContext(submit, lambda _: None, lambda *_: None, lambda: 0))
            namespace = item.on_order_book_change.__globals__
            namespace['POWERS'] = np.zeros((1, 5), dtype=np.int64)
            namespace['COEFFICIENTS'] = np.array([10.])
            namespace['THRESHOLD'] = 1.

        for index in range(8):
            book = snapshot(index * 1_000_000, 100+index)
            original.on_order_book_change(book, [])
            callbacks.on_order_book_change(book, [])
            self.assertEqual(orders[0], orders[1])
            self.assertEqual(original._inventory, accelerated._inventory)
            self.assertEqual(original._orders, accelerated._orders)
            if index % 2:
                order_id = str(len(orders[0]))
                for item in (original, accelerated):
                    item.on_private_order_update(PrivateOrderEvent(
                        timestamp_us=book.timestamp_us, order_id=order_id,
                        status=OrderStatus.PARTIALLY_FILLED, filled_quantity=7,
                        remaining_quantity=13, fill_price=book.bids[-1].price))
                    item.on_private_order_update(PrivateOrderEvent(
                        timestamp_us=book.timestamp_us, order_id=order_id,
                        status=OrderStatus.CANCELED, remaining_quantity=13))
            for item in (original, accelerated):
                namespace = item.on_order_book_change.__globals__
                if index == 3:
                    namespace['COEFFICIENTS'][0] = -10.
                elif index == 5:
                    namespace['POWERS'] = np.zeros((2, 5), dtype=np.int64)
                    namespace['COEFFICIENTS'] = np.array([20., 30.])
                elif index == 6:
                    namespace['THRESHOLD'] = 100.


@unittest.skipIf(TrendCallbacks is None, 'native trend callback is not built')
class NativeTrendTests(unittest.TestCase):
    def make_strategies(self):
        path = Path(__file__).resolve().parents[1] / 'strategies' / 'archive' / 'round1' / 'trend_follower.py'
        original, accelerated = load_strategy_from_file(path), load_strategy_from_file(path)
        orders = [[], []]
        for item, sent in zip((original, accelerated), orders):
            def submit(request, sent=sent):
                sent.append(request.model_dump())
                return str(len(sent))
            item._attach_context(StrategyContext(submit, lambda _: None, lambda *_: None, lambda: 0))
        callbacks = TrendCallbacks(accelerated, accelerated.on_order_book_change.__globals__)
        self.assertFalse(callbacks.market_only)
        return original, accelerated, callbacks, orders

    def test_top_and_full_callbacks_match_original_trend(self):
        for use_top in (False, True):
            original, accelerated, callbacks, orders = self.make_strategies()
            for index in range(200):
                timestamp = index * 10_000
                book = snapshot(timestamp, 100 + index % 7)
                trades = [trade(timestamp, 2**80 if index % 17 == 0 else 3,
                                'bid' if index % 3 == 0 else 'ask',
                                'user' if index % 2 == 0 else 'market')]
                if index % 11 == 0:
                    book.asks = []
                original.on_order_book_change(book, trades)
                if use_top:
                    # The trend strategy sees the first quote, including our own orders.
                    bid = SimpleNamespace(price=book.bids[0].price) if book.bids else None
                    ask = SimpleNamespace(price=book.asks[0].price) if book.asks else None
                    callbacks.on_top(timestamp, bid, ask, trades)
                else:
                    callbacks.on_order_book_change(book, trades)
                self.assertEqual(orders[0], orders[1])
                self.assertEqual(original._order_in_flight, accelerated._order_in_flight)
                self.assertEqual(original._current_order_side, accelerated._current_order_side)
                if index % 5 == 0 and orders[0]:
                    event = PrivateOrderEvent(timestamp_us=timestamp, order_id=str(len(orders[0])),
                                              status=OrderStatus.FILLED, filled_quantity=1,
                                              remaining_quantity=0, fill_price=100)
                    original.on_private_order_update(event)
                    accelerated.on_private_order_update(event)

    def test_cancel_and_reject_keep_existing_inflight_behavior(self):
        for status in (OrderStatus.CANCELED, OrderStatus.REJECTED):
            original, accelerated, callbacks, orders = self.make_strategies()
            book = snapshot(0)
            trades = [trade(0)]
            original.on_order_book_change(book, trades)
            callbacks.on_top(0, SimpleNamespace(price=100), SimpleNamespace(price=100), trades)
            for item in (original, accelerated):
                item.on_private_order_update(PrivateOrderEvent(timestamp_us=5000, order_id='1', status=status))
                self.assertTrue(item._order_in_flight)
                self.assertEqual(item._current_order_side, Side.SELL)
            original.on_order_book_change(snapshot(10_000), trades)
            callbacks.on_top(10_000, None, None, trades)
            self.assertEqual(orders[0], orders[1])
            self.assertEqual(len(orders[0]), 1)

    def test_user_trades_and_user_quotes_are_included(self):
        original, accelerated, callbacks, orders = self.make_strategies()
        book = snapshot(0)
        trades = [trade(0, taker_owner='user')]
        original.on_order_book_change(book, trades)
        callbacks.on_order_book_change(book, trades)
        self.assertEqual(orders[0], orders[1])
        self.assertEqual(orders[0][0]['price'], book.asks[0].price)
        self.assertEqual(orders[0][0]['quantity'], 1)

    def test_no_trades_and_inflight_orders_do_not_read_quotes(self):
        original, accelerated, callbacks, orders = self.make_strategies()
        original.on_order_book_change(None, [])
        callbacks.on_order_book_change(None, [])
        callbacks.on_top(0, None, None, [])
        original._order_in_flight = accelerated._order_in_flight = True
        original.on_order_book_change(None, None)
        callbacks.on_order_book_change(None, None)
        callbacks.on_top(0, None, None, None)
        self.assertEqual(orders, [[], []])

    def test_invalid_trade_side_raises_like_original(self):
        original, _, callbacks, _ = self.make_strategies()
        trades = [SimpleNamespace(quantity=1, book_side='unknown')]
        for fn in (original.on_order_book_change, callbacks.on_order_book_change):
            with self.assertRaises(KeyError):
                fn(snapshot(0), trades)
