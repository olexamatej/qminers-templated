"""Focused channel causality and in-flight order exposure checks; no market data."""
import ast
import importlib.util
from pathlib import Path
from types import SimpleNamespace
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
spec = importlib.util.spec_from_file_location('channel_short', HERE/'strategy.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class ChannelTests(unittest.TestCase):
    def policy(self):
        s = module.HybridTakeReplace()
        s.CB_ACTION = 3
        s.CB_WINDOW_US = 1_000_000
        s.CB_HOLD_US = 250_000
        s.CB_BREAK = 1.0
        s.cancel_order = lambda oid: None
        self.sent = []
        def send(req):
            self.sent.append(req)
            return 'sent-'+str(len(self.sent))
        s.send_order = send
        return s

    def seed(self, s, price=100.0):
        for t in range(0, 1_000_001, 100_000):
            s._channel(t, price)

    def test_full_warmup_and_recent_sample_exclusion(self):
        s = self.policy()
        s._channel(0, 100.0)
        s._channel(900_000, 90.0)
        self.assertFalse(s.cb_active)
        s._channel(1_000_000, 98.0)
        self.assertTrue(s.cb_active)
        # The 900ms low is not in the eligible <=750ms channel.
        self.assertEqual(s.cb_lows[0][1], 100.0)
        self.assertEqual(s.cb_sign, -1)

    def test_longs_require_mirror_setting(self):
        s = self.policy()
        self.seed(s)
        s._channel(1_100_000, 102.0)
        self.assertFalse(s.cb_active)
        s.CB_DIRECTION = 1
        s._channel(1_100_001, 102.0)
        self.assertTrue(s.cb_active)
        self.assertEqual(s.cb_sign, 1)

    def test_fade_reverses_selected_break_direction(self):
        s = self.policy()
        s.CB_FADE = True
        self.seed(s)
        s._channel(1_100_000, 98.0)
        self.assertEqual(s.cb_sign, 1)

    def test_hold_expires_without_future_or_price_trigger(self):
        s = self.policy()
        self.seed(s)
        s._channel(1_100_000, 98.0)
        s._channel(1_350_000, 100.0)
        self.assertFalse(s.cb_active)

    def test_history_is_bounded(self):
        s = self.policy()
        for t in range(0, 100_000_000, 100_000):
            s._channel(t, 100.0 + (t//100_000)%3)
        self.assertLessEqual(len(s.cb_pending), 3)
        self.assertLessEqual(len(s.cb_lows), 11)
        self.assertLessEqual(len(s.cb_highs), 11)

    def test_short_ioc_opens_negative_inventory_and_reserves_cancels(self):
        s = self.policy()
        s.cb_sign = -1
        s.b1, s.a1 = 99, 100
        s.orders = {'canceling': [-1, 100, 50, 2, 0]}
        s._channel_ioc(1_000_000, 1)
        self.assertEqual(self.sent[0].side, module._SELL)
        self.assertEqual(self.sent[0].quantity, 25)
        self.assertEqual(self.sent[0].price, 99)
        self.assertEqual(sum(o[2] for o in s.orders.values()), 75)
        s._channel_ioc(1_300_000, 1)
        self.assertEqual(len(self.sent), 1)

    def test_passive_target_reserves_cancels_and_pending_ioc(self):
        s = self.policy()
        s.inv = -25
        s.lim = (-75, 75)
        s.orders = {'canceling': [-1, 100, 30, 2, 0], 'ioc': [-1, 99, 10, 0, module._TAKE]}
        s._channel_side(-1, 100, 100, 100)
        self.assertEqual(self.sent[0].quantity, 10)
        self.assertEqual(self.sent[0].side, module._SELL)
        s._channel_side(1, 99, 99, 99)
        self.assertEqual(len(self.sent), 1)

    def test_fill_accounting_crosses_zero_once(self):
        s = self.policy()
        s.cb_active = True
        s.inv = 10
        s.orders = {'short': [-1, 99, 50, 0, module._TAKE]}
        s.on_private_order_update(SimpleNamespace(order_id='short',status=module._PART,
                                                 filled_quantity=30,remaining_quantity=20))
        s.on_private_order_update(SimpleNamespace(order_id='short',status=module._FILLED,
                                                 filled_quantity=20,remaining_quantity=0))
        self.assertEqual(s.inv, -40)
        self.assertEqual(s.cb_min_inventory, -40)
        self.assertEqual(s.cb_short_fills, 50)
        self.assertNotIn('short', s.orders)

    def test_hb25_feature_contract_is_unchanged(self):
        def feature_ast(path):
            tree = ast.parse(path.read_text())
            return [ast.dump(n, include_attributes=False) for n in ast.walk(tree)
                    if isinstance(n,ast.FunctionDef) and n.name == '_features'][0]
        self.assertEqual(feature_ast(HERE/'strategy.py'),feature_ast(ROOT/'strategies/hybrid_mm_hb5_r2vol.py'))
        self.assertEqual(module.HybridTakeReplace.CB_ACTION,0)


if __name__ == '__main__':
    unittest.main()
