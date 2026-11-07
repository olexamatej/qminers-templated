"""Synthetic behavior checks only; no tape, simulator replay, or PnL measurement."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import random
import unittest

from simulator.models import BookOrderView, OrderBookSnapshot, OrderStatus, OrderType, PrivateOrderEvent, Side
from simulator.strategy import StrategyContext

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1] / 'research/ifj_astra_20261107/runner-records/client-ifj-baseline/source/strategy.py'


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.InsertFairMM


Original = load(BASE, 'original_ifj')
Candidate = load(HERE / 'strategy.py', 'timing_ifj')


def attach(strategy):
    trace = []
    counter = [0]
    def send(request):
        counter[0] += 1
        trace.append(('send', request.model_dump()))
        return str(counter[0])
    strategy._attach_context(StrategyContext(send, lambda oid: trace.append(('cancel', oid)),
                                            lambda oid, qty: trace.append(('modify', oid, qty)), lambda: 0))
    return trace


def book(now, bid=100, spread=1, seed=0):
    return OrderBookSnapshot(now,
        [BookOrderView(str(2 * seed + 10000), Side.BUY, bid, 100, 'market')],
        [BookOrderView(str(2 * seed + 10001), Side.SELL, bid + spread, 100, 'market')])


def controlled(pred, **params):
    strategy = Candidate()
    strategy.QUOTE = 0
    strategy.C_PERSIST_US = 0
    for key, value in params.items():
        setattr(strategy, key, value)
    strategy.last_take = 0
    strategy.c_take_pred = 1.0 if pred > 0 else -1.0
    strategy._features = lambda *args: ((pred - strategy.INTERCEPT) / strategy.COEF[0],) + (0.0,) * 14
    strategy._vol = lambda *args: None
    return strategy, attach(strategy)


class TimingTests(unittest.TestCase):
    def test_parent_hash_and_unchanged_contract(self):
        self.assertEqual(hashlib.sha256(BASE.read_bytes()).hexdigest(),
                         'e5e5fe0247820c6b0b024f9adc86bbb18ed76bf516287ef3b1188d7001ef058b')
        def parts(path):
            cls = next(node for node in ast.parse(path.read_text()).body if isinstance(node, ast.ClassDef))
            return {node.name: ast.dump(node) for node in cls.body if isinstance(node, ast.FunctionDef)}
        old, new = parts(BASE), parts(HERE / 'strategy.py')
        for name in old.keys() - {'__init__', 'on_order_book_change', '_take'}:
            self.assertEqual(old[name], new[name], name)
        for key, value in vars(Original).items():
            if key.isupper():
                self.assertEqual(getattr(Candidate, key), value, key)

    def test_disabled_retains_50ms_even_for_strong_reversal(self):
        strategy, trace = controlled(-3.0, C_ENABLED=0)
        strategy.c_take_pred = 3.0
        strategy.on_order_book_change(book(49999), [])
        self.assertFalse(trace)
        strategy.on_order_book_change(book(50000), [])
        self.assertEqual(strategy.n_take, 1)

    def test_grid(self):
        configs = json.loads((HERE / 'configs.json').read_text())
        self.assertEqual(len(configs), 73)
        self.assertEqual(len({item['name'] for item in configs}), 73)
        self.assertEqual(sum(item['params']['C_ENABLED'] == 0 for item in configs), 1)
        self.assertTrue(all(item['name'].startswith('C') for item in configs))
        self.assertEqual(len({json.dumps(item['params'], sort_keys=True) for item in configs}), 73)
        for item in configs:
            for key in item['params']:
                self.assertTrue(hasattr(Candidate, key))
            if not item['params']['C_ENABLED']:
                continue
            strategy, trace = controlled(3.0, **item['params'])
            strategy.gated = strategy.C_REGIME == 2
            strategy.on_order_book_change(book(strategy.C_FAST_US - 1), [])
            self.assertFalse(trace)
            strategy.on_order_book_change(book(strategy.C_FAST_US), [])
            self.assertEqual(strategy.n_take, 1, item['name'])

    def test_reinforcement_minimum_interval_and_side_symmetry(self):
        for sign in (-1, 1):
            strategy, trace = controlled(sign * 2.0)
            strategy.on_order_book_change(book(4999), [])
            self.assertFalse(trace)
            strategy.on_order_book_change(book(5000), [])
            self.assertEqual(strategy.n_take, 1)
            self.assertEqual(trace[-1][1]['side'], Side.BUY if sign > 0 else Side.SELL)
            self.assertEqual(trace[-1][1]['quantity'], 100)

    def test_reversal_needs_strong_current_signal(self):
        for sign in (-1, 1):
            strategy, trace = controlled(sign * 2.0)
            strategy.c_take_pred = -sign * 2.0
            strategy.on_order_book_change(book(5000), [])
            self.assertEqual(strategy.n_take, 1)
            weak, trace = controlled(sign * 1.0)
            weak.c_take_pred = -sign * 2.0
            weak.on_order_book_change(book(5000), [])
            self.assertFalse(trace)
            weak.on_order_book_change(book(50000), [])
            self.assertEqual(weak.n_take, 1)

    def test_confirmation_matures_and_resets_after_send(self):
        strategy, trace = controlled(1.5, C_PERSIST_US=10000)
        strategy.c_take_pred = 1.5
        for now in (5000, 14999):
            strategy.on_order_book_change(book(now), [])
            self.assertFalse(trace)
        strategy.on_order_book_change(book(15000), [])
        self.assertEqual(strategy.n_take, 1)
        oid = next(iter(strategy.orders))
        strategy.on_private_order_update(PrivateOrderEvent(timestamp_us=20000, order_id=oid, status=OrderStatus.CANCELED))
        strategy.on_order_book_change(book(20000), [])
        self.assertEqual(strategy.n_take, 1)
        strategy.on_order_book_change(book(30000), [])
        self.assertEqual(strategy.n_take, 2)

    def test_confirmation_reset_on_weak_opposite_invalid_or_wide(self):
        for interruption in ('weak', 'opposite', 'invalid', 'wide'):
            strategy, _ = controlled(1.5, C_PERSIST_US=10000)
            strategy.c_take_pred = 1.5
            self.assertFalse(strategy._timing_ready(5000, 1.5, 1))
            if interruption == 'invalid':
                strategy.on_order_book_change(OrderBookSnapshot(10000, [], []), [])
            else:
                pred = {'weak': 1.0, 'opposite': -1.5, 'wide': 1.5}[interruption]
                strategy._timing_ready(10000, pred, 3 if interruption == 'wide' else 1)
            self.assertFalse(strategy._timing_ready(15000, 1.5, 1), interruption)
            self.assertTrue(strategy._timing_ready(25000, 1.5, 1), interruption)

    def test_regime_restriction_and_original_timeout(self):
        for regime in (1, 2):
            strategy, trace = controlled(2.0, C_REGIME=regime)
            strategy.gated = regime == 1
            strategy.on_order_book_change(book(5000), [])
            self.assertFalse(trace)
            strategy.on_order_book_change(book(50000), [])
            self.assertEqual(strategy.n_take, 1)

    def test_pending_take_and_snipe_guard(self):
        for kind in (1, 3):
            for state in (0, 1, 2):
                strategy, trace = controlled(2.0)
                strategy.orders['pending'] = [1, 101, 100, state, kind]
                strategy.on_order_book_change(book(5000), [])
                self.assertFalse(trace)
                self.assertEqual(strategy.last_take, 0)
                self.assertEqual(strategy.c_take_pred, 1.0)

    def test_risk_capacity_and_unwind_block_early_take(self):
        strategy, trace = controlled(2.0)
        strategy.inv = 100
        strategy.on_order_book_change(book(5000), [])
        self.assertFalse(trace)
        strategy, trace = controlled(2.0)
        strategy.unwind_id = 'unwind'
        strategy.on_order_book_change(book(5000), [])
        self.assertFalse(trace)

    def test_disabled_exact_original_order_and_private_event_trace(self):
        original, candidate = Original(), Candidate()
        candidate.C_ENABLED = 0
        traces = [attach(original), attach(candidate)]
        rng = random.Random(613)
        now = 0
        for index in range(600):
            now += rng.choice((0, 1000, 5000, 15000, 50000))
            snapshot = book(now, 100 + (index // 100) % 2, 2 if index % 100 == 50 else 1, index)
            if index % 41 == 0:
                snapshot.asks.clear()
            for strategy in (original, candidate):
                strategy.on_order_book_change(snapshot, [])
            self.assertEqual(traces[0], traces[1])
            self.assertEqual(original.orders, candidate.orders)
            for oid in list(original.orders):
                order = original.orders[oid]
                status = rng.choice((OrderStatus.CANCELED, OrderStatus.FILLED, OrderStatus.REJECTED))
                event = PrivateOrderEvent(timestamp_us=now, order_id=oid, status=status,
                    filled_quantity=order[2] if status == OrderStatus.FILLED else 0,
                    remaining_quantity=0, fill_price=order[1])
                for strategy in (original, candidate):
                    strategy.on_private_order_update(event)
                self.assertEqual(traces[0], traces[1])
                self.assertEqual(original.orders, candidate.orders)
                self.assertEqual(original.inv, candidate.inv)
            self.assertEqual(original.stats(), candidate.stats())
        self.assertGreater(len(traces[0]), 100)


if __name__ == '__main__':
    unittest.main(verbosity=2)
