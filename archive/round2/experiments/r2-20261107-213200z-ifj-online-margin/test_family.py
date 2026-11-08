"""Synthetic behavior checks only: no market tape, simulator replay or PnL."""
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


Original = load(BASE, 'ifj_original')
Candidate = load(HERE / 'strategy.py', 'ifj_family_b')


def attach(strategy):
    actions = []
    serial = [0]
    def send(order):
        serial[0] += 1
        actions.append(('send', order.model_dump()))
        return str(serial[0])
    strategy._attach_context(StrategyContext(send, lambda oid: actions.append(('cancel', oid)),
        lambda oid, qty: actions.append(('modify', oid, qty)), lambda: 0))
    return actions


def book(now, bid=100, ask=102, serial=10000):
    return OrderBookSnapshot(now,
        [BookOrderView(str(serial), Side.BUY, bid, 500, 'market')],
        [BookOrderView(str(serial + 1), Side.SELL, ask, 500, 'market')])


class FamilyTests(unittest.TestCase):
    def test_source_and_grid(self):
        self.assertEqual(hashlib.sha256(BASE.read_bytes()).hexdigest(),
            'e5e5fe0247820c6b0b024f9adc86bbb18ed76bf516287ef3b1188d7001ef058b')
        configs = json.loads((HERE / 'configs.json').read_text())
        self.assertEqual(len(configs), 73)
        self.assertEqual(len({json.dumps(c['params'], sort_keys=True) for c in configs}), 73)
        for c in configs:
            self.assertTrue(c['name'].startswith('B'))
            self.assertTrue(all(k.startswith('CAL_') and hasattr(Candidate, k) for k in c['params']))
        self.assertEqual(sum(c['params']['CAL_ENABLE'] == 0 for c in configs), 1)
        self.assertEqual(Candidate.COEF, Original.COEF)
        self.assertEqual(Candidate.INTERCEPT, Original.INTERCEPT)
        def methods(path):
            cls = next(n for n in ast.parse(path.read_text()).body if isinstance(n, ast.ClassDef))
            return {n.name: ast.dump(n) for n in cls.body if isinstance(n, ast.FunctionDef)}
        before, after = methods(BASE), methods(HERE / 'strategy.py')
        for name in before.keys() - {'__init__', 'on_order_book_change'}:
            self.assertEqual(before[name], after[name], name)

    def test_maturity_exact_boundary_and_sign_symmetry(self):
        states = []
        for sign in (1, -1):
            s = Candidate()
            s._cal_observe(0, 100, sign * 2, 2, 500, 500)
            s._cal_observe(499999, 100 + sign * 1, 0, 2, 500, 500)
            self.assertEqual(s.cal_ewma, [0, 0])
            self.assertEqual(s.cal_updates, [0, 0])
            s._cal_observe(500000, 100 + sign * 3, 0, 2, 500, 500)
            self.assertAlmostEqual(s.cal_ewma[0], s.cal_alpha)
            self.assertEqual(s.cal_updates, [1, 0])
            states.append(s.cal_ewma)
        self.assertEqual(*states)

    def test_gap_uses_asof_mid_not_post_horizon_price(self):
        s = Candidate()
        s._cal_observe(0, 100, 2, 2, 500, 500)
        s._cal_observe(400000, 101, 0, 2, 500, 500)
        s._cal_observe(900000, 200, 0, 2, 500, 500)
        self.assertAlmostEqual(s.cal_ewma[0], -s.cal_alpha)

    def test_regime_recorded_at_origin_and_pooling(self):
        for separate in (0, 1):
            s = Candidate()
            s.CAL_SEPARATE = separate
            s.gated = True
            s._cal_observe(0, 100, 2, 2, 500, 500)
            s.gated = False
            s._cal_observe(500000, 103, 0, 2, 500, 500)
            self.assertEqual(s.cal_updates, [0, 1] if separate else [1, 0])
            self.assertEqual(s._cal_correction() == 0, bool(separate))

    def test_sampling_and_state_bounds(self):
        s = Candidate()
        s.CAL_SAMPLE_US = 1  # Hard 20 Hz ceiling survives a faster override.
        s.CAL_HORIZON_US = 100000000
        for now in range(0, 2000000, 1000):
            s._cal_observe(now, 100, 2, 2, 500, 500)
        self.assertEqual(len(s.cal_pending), s.CAL_QUEUE_MAX)
        due = [v[0] for v in s.cal_pending]
        self.assertTrue(all(b - a >= 50000 for a, b in zip(due, due[1:])))
        s._cal_observe(200000000, 1e6, 0, 2, 500, 500)
        self.assertEqual(len(s.cal_pending), 0)
        self.assertLessEqual(abs(s.cal_ewma[0]), s.CAL_RESID_CLAMP)
        s.cal_ewma[0] = 6
        self.assertEqual(s._cal_correction(), s.CAL_CLAMP)
        s.cal_ewma[0] = -6
        self.assertEqual(s._cal_correction(), -s.CAL_CLAMP)
        weak = Candidate()
        for now in range(0, 1000000, 50000):
            weak._cal_observe(now, 100, 1.3, 2, 500, 500)
        self.assertEqual(weak.cal_pending, [])

    def test_ioc_margin_changes_orders_but_preserves_cooldown_and_passive_formula(self):
        for sign in (1, -1):
            for residual, expected in ((0, False), (1, True), (-1, False)):
                s = Candidate()
                s.QUOTE = 0
                s.cal_ewma[0] = residual
                forecast = sign * 1.3
                s._features = lambda *args: ((forecast - s.INTERCEPT) / s.COEF[0],) + (0,) * 14
                actions = attach(s)
                s.on_order_book_change(book(0), [])
                sends = [a for a in actions if a[0] == 'send']
                self.assertEqual(bool(sends), expected)
                if expected:
                    self.assertEqual(sends[0][1]['order_type'], OrderType.IOC)
                    self.assertEqual(sends[0][1]['side'], Side.BUY if sign > 0 else Side.SELL)
                    s.orders.clear()
                    s.on_order_book_change(book(49999), [])
                    self.assertEqual(sum(a[0] == 'send' for a in actions), 1)
                    s.on_order_book_change(book(50000), [])
                    self.assertEqual(sum(a[0] == 'send' for a in actions), 2)
        a, b = Original(), Candidate()
        a.TAKE_TH = b.TAKE_TH = 0
        b.cal_ewma = [6, -6]
        aa, bb = attach(a), attach(b)
        for i in range(50):
            snap = book(i * 50000, 100 + i % 3, 102 + i % 3, 10000 + i * 2)
            a.on_order_book_change(snap, [])
            b.on_order_book_change(snap, [])
        self.assertEqual(aa, bb)

    def test_disabled_complete_action_and_private_lifecycle_parity(self):
        a, b = Original(), Candidate()
        b.CAL_ENABLE = 0
        b.cal_ewma = [6, -6]  # Disabled even with existing calibration state.
        aa, bb = attach(a), attach(b)
        rng = random.Random(824)
        for i in range(600):
            bid = 100 + rng.randrange(-4, 5)
            snap = book(i * 25000, bid, bid + rng.randrange(1, 5), 10000 + 2 * i)
            a.on_order_book_change(snap, [])
            b.on_order_book_change(snap, [])
            if i % 7 == 0:
                for oid, order in list(a.orders.items()):
                    status = OrderStatus.CANCELED if order[3] == 2 else OrderStatus.FILLED
                    event = PrivateOrderEvent(timestamp_us=snap.timestamp_us, order_id=oid,
                        status=status, filled_quantity=order[2] if status == OrderStatus.FILLED else 0,
                        remaining_quantity=0, fill_price=order[1])
                    a.on_private_order_update(event)
                    b.on_private_order_update(event)
            self.assertEqual(aa, bb)
            self.assertEqual(a.orders, b.orders)
            self.assertEqual(a.inv, b.inv)
            self.assertEqual(a.pred, b.pred)
        self.assertEqual(b.cal_updates, [0, 0])
        self.assertEqual(b.cal_pending, [])


if __name__ == '__main__':
    unittest.main()
