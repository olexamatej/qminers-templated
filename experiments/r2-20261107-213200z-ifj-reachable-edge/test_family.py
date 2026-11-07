"""Synthetic behavior checks only; no market tape or economic measurements."""
import ast
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import unittest

from simulator.models import BookOrderView, OrderBookSnapshot, PrivateOrderEvent, OrderStatus, Side
from simulator.strategy import StrategyContext

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1] / 'research/ifj_astra_20261107/runner-records/client-ifj-baseline/source/strategy.py'


def load(path):
    spec = importlib.util.spec_from_file_location('family_fixture', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.InsertFairMM


Original, Candidate = load(BASE), load(HERE / 'strategy.py')


def attach(strategy):
    actions = []
    def submit(request):
        oid = 'user-' + str(len(actions))
        actions.append(('send', oid, request.model_dump()))
        return oid
    strategy._attach_context(StrategyContext(submit, lambda oid: actions.append(('cancel', oid)),
                                              lambda oid, q: None, lambda: 0))
    return actions


def book(sign=1):
    side = Side.SELL if sign == 1 else Side.BUY
    return [BookOrderView(str(i), side, 100 + sign * d, q, owner)
            for i, (d, q, owner) in enumerate([(1, 900, 'user'), (1, 10, 'market'),
                (1, 14, 'market'), (2, 20, 'market'), (4, 30, 'market'), (6, 40, 'market')])]


class FamilyTests(unittest.TestCase):
    def test_source_and_unchanged_methods(self):
        self.assertEqual(hashlib.sha256(BASE.read_bytes()).hexdigest(),
                         'e5e5fe0247820c6b0b024f9adc86bbb18ed76bf516287ef3b1188d7001ef058b')
        def methods(path):
            cls = next(n for n in ast.parse(path.read_text()).body if isinstance(n, ast.ClassDef))
            return {n.name: ast.dump(n) for n in cls.body if isinstance(n, ast.FunctionDef)}
        before, after = methods(BASE), methods(HERE / 'strategy.py')
        for name in before.keys() - {'on_order_book_change', '_take'}:
            self.assertEqual(before[name], after[name], name)
        for name in dir(Original):
            if name.isupper():
                self.assertEqual(getattr(Original, name), getattr(Candidate, name), name)

    def test_manifest(self):
        configs = json.loads((HERE / 'configs.json').read_text())
        self.assertEqual(len(configs), 73)
        self.assertEqual(len({c['name'] for c in configs}), 73)
        self.assertEqual(sum(c['params']['REACH_ENABLED'] == 0 for c in configs), 1)
        for config in configs:
            self.assertTrue(config['name'].startswith('A'))
            self.assertTrue(set(config['params']) <= {k for k in dir(Candidate) if k.startswith('REACH_')})
        self.assertEqual(len({json.dumps(c['params'], sort_keys=True) for c in configs}), 73)

    def test_marginal_depth_symmetry_and_caps(self):
        # Exhaustive finite property domain: 108 mirrored combinations.
        for sign, haircut, levels, fraction, forecast in itertools.product(
                [-1, 1], [0, .35], [1, 2, 4], [0, .25, 1], [1.4, 2.5, 5]):
            with self.subTest(sign=sign, haircut=haircut, levels=levels, fraction=fraction, forecast=forecast):
                s = Candidate()
                s.REACH_HAIRCUT, s.REACH_MAX_LEVELS, s.REACH_DEPTH_FRACTION = haircut, levels, fraction
                s.inv = -sign * 100
                actions = attach(s)
                s._reachable_take(sign, book(sign), 100, sign * forecast, .4, 77)
                accepted = [(d, q) for d, q in [(1, 24), (2, 20), (4, 30), (6, 40)][:levels]
                            if sign * ((100 + sign * forecast) - (100 + sign * d)) > .4 + haircut]
                if not accepted:
                    self.assertEqual(actions, [])
                    self.assertEqual(s.last_take, -10**18)
                    continue
                request = actions[0][2]
                self.assertEqual(request['price'], 100 + sign * accepted[-1][0])
                self.assertEqual(request['quantity'], min(200, int(sum(q for _, q in accepted) * fraction)) if fraction else 200)
                self.assertEqual(request['side'], Side.BUY if sign > 0 else Side.SELL)
                self.assertEqual(s.last_take, 77)

    def test_exact_margin_boundary(self):
        for sign in [-1, 1]:
            s = Candidate()
            s.REACH_HAIRCUT = 0
            s.REACH_MAX_LEVELS = 4
            actions = attach(s)
            s._reachable_take(sign, book(sign), 100, sign * 2.5, .5, 10)
            self.assertEqual(actions[0][2]['price'], 100 + sign)
            self.assertEqual(actions[0][2]['quantity'], 24)

    def test_pending_take_and_zero_depth_do_not_send(self):
        for blocked in ['pending', 'zero', 'empty']:
            s = Candidate()
            actions = attach(s)
            s.orders['quote'] = [1, 99, 10, 1, 0]
            if blocked == 'pending':
                s.orders['take'] = [1, 101, 10, 0, 1]
            if blocked == 'zero':
                s.REACH_DEPTH_FRACTION = .001
            s._reachable_take(1, [] if blocked == 'empty' else book(), 100, 5, .4, 20)
            self.assertEqual(actions, [])
            self.assertEqual(s.orders['quote'][3], 1)

    def test_original_risk_capacity(self):
        for sign, inventory in itertools.product([-1, 1], [-100, -50, 0, 50, 100]):
            s = Candidate()
            s.inv = inventory
            s.REACH_DEPTH_FRACTION = 0
            s.orders['other'] = [sign, 100, 7, 0, 2]
            actions = attach(s)
            s._reachable_take(sign, book(sign), 100, sign * 5, .4, 20)
            room = 100 - sign * inventory - 7
            self.assertEqual([a[2]['quantity'] for a in actions], [room] if room > 0 else [])

    def test_callback_regime_routing_and_cooldown(self):
        for mode, gated, sign in itertools.product([0, 1, 2], [False, True], [-1, 1]):
            s = Candidate()
            s.REACH_MODE = mode
            s.REACH_MAX_LEVELS = 4
            s.REACH_HAIRCUT = 0
            s.REACH_DEPTH_FRACTION = 0
            s.QUOTE = 0
            # Force only the test forecast/gate; production coefficients remain unchanged.
            s._features = lambda *args: ((sign * 5 - s.INTERCEPT) / s.COEF[0],) + (0,) * 14
            s._vol = lambda *args: None
            s.gated = gated
            actions = attach(s)
            snapshot = OrderBookSnapshot(100_000, book(-1), book(1))
            s.on_order_book_change(snapshot, [])
            applicable = mode == 0 or mode == (2 if gated else 1)
            self.assertEqual(actions[0][2]['price'], 100 + sign * (4 if applicable else 1))
            count = len(actions)
            snapshot.timestamp_us += 1
            s.on_order_book_change(snapshot, [])
            self.assertEqual(len(actions), count)

    def test_disabled_callback_and_private_event_parity(self):
        a, b = Original(), Candidate()
        b.REACH_ENABLED = 0
        actions_a, actions_b = attach(a), attach(b)
        # Synthetic callback history with inserts, gaps, volatility, fills and cancellations.
        for i in range(100):
            mid = 100 + (i % 13)
            bids = [BookOrderView(str(i * 10 + j), Side.BUY, mid - 1 - j, 10 + j, 'market') for j in range(3)]
            asks = [BookOrderView(str(i * 10 + j + 3), Side.SELL, mid + j, 15 + j, 'market') for j in range(3)]
            snap = OrderBookSnapshot(i * 60_000, bids, asks)
            a.on_order_book_change(snap, [])
            b.on_order_book_change(snap, [])
            self.assertEqual(actions_a, actions_b)
            self.assertEqual(a.orders, b.orders)
            for oid in list(a.orders):
                qty = a.orders[oid][2]
                status = OrderStatus.FILLED if i % 3 == 0 else OrderStatus.CANCELED
                event = PrivateOrderEvent(timestamp_us=snap.timestamp_us + 5000, order_id=oid,
                    status=status, filled_quantity=qty if status == OrderStatus.FILLED else 0,
                    remaining_quantity=0, fill_price=a.orders[oid][1])
                a.on_private_order_update(event)
                b.on_private_order_update(event)
                self.assertEqual(actions_a, actions_b)
                self.assertEqual(a.orders, b.orders)
                self.assertEqual(a.inv, b.inv)
        self.assertGreater(len(actions_a), 10)


if __name__ == '__main__':
    unittest.main()
