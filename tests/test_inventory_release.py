"""Behavior checks for conditional inventory release, without market-data tuning."""
import importlib.util
from pathlib import Path
import unittest

from simulator.models import OrderStatus, PrivateOrderEvent, Side
from simulator.strategy import StrategyContext

PATH = Path(__file__).parents[1] / 'experiments/r3-20261108-012300z-inventory-release/strategy.py'
spec = importlib.util.spec_from_file_location('inventory_release', PATH)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class ReleaseTests(unittest.TestCase):
    def strategy(self, sign=1):
        s = module.HybridTakeReplace()
        s.RELEASE_AFTER_US = 1_000_000
        s.inv = sign * 100
        s.b1, s.a1 = 9999, 10000
        s.lim = (100, 100)
        self.sent, self.canceled = [], []
        def submit(order):
            self.sent.append(order)
            return str(len(self.sent))
        s._attach_context(StrategyContext(submit, self.canceled.append, lambda *args: None, lambda: 2_000_000))
        return s

    def mature(self, s, pred=0, spread=1):
        self.assertFalse(s._release(1_000_000, pred, spread))
        return s._release(2_000_000, pred, spread)

    def test_runner_constructor_parameters(self):
        from simulator.main import load_strategy_from_file
        s = load_strategy_from_file(PATH, parameters={"RELEASE_AFTER_US": 5000000, "MAX_POS": 60, "TRACE_WINDOW": [1, 2]})
        self.assertEqual((s.RELEASE_AFTER_US, s.MAX_POS, s.TRACE_WINDOW), (5000000, 60, [1, 2]))

    def test_long_and_short_reduce_only_excess(self):
        for sign, side, price in ((1, Side.SELL, 9999), (-1, Side.BUY, 10000)):
            s = self.strategy(sign)
            self.assertTrue(self.mature(s))
            self.assertEqual((self.sent[0].side, self.sent[0].price, self.sent[0].quantity), (side, price, 40))
            self.assertTrue(s._release(2_100_000, 0, 1))
            self.assertEqual(len(self.sent), 1)

    def test_waits_for_live_pending_cancel_and_pending_ioc(self):
        for state, kind in ((0, 0), (1, 0), (2, 0), (0, 8)):
            s = self.strategy()
            s.orders['old'] = [1, 9999, 20, state, kind]
            self.assertTrue(self.mature(s))
            self.assertEqual(self.sent, [])
            if kind < 8:
                self.assertEqual(s.orders['old'][3], 2)

    def test_cancel_confirmation_allows_reduction(self):
        s = self.strategy()
        s.orders['old'] = [1, 9999, 20, 1, 0]
        self.mature(s)
        s.on_private_order_update(PrivateOrderEvent(timestamp_us=2_005_000,order_id='old',status=OrderStatus.CANCELED))
        self.assertTrue(s._release(2_006_000, 0, 1))
        self.assertEqual(self.sent[0].quantity, 40)

    def test_partial_fill_and_cancel_recompute_excess(self):
        s = self.strategy()
        self.mature(s)
        s.on_private_order_update(PrivateOrderEvent(timestamp_us=2_005_000,order_id='1',status=OrderStatus.PARTIALLY_FILLED,filled_quantity=20,remaining_quantity=20,fill_price=9999))
        self.assertEqual(s.inv, 80)
        self.assertTrue(s._release(2_100_000, 0, 1))
        self.assertEqual(len(self.sent), 1)
        s.on_private_order_update(PrivateOrderEvent(timestamp_us=2_105_000,order_id='1',status=OrderStatus.CANCELED))
        s._release(2_201_000, 0, 1)
        self.assertEqual(self.sent[-1].quantity, 20)

    def test_hysteresis_and_rearmed_take_cap(self):
        s = self.strategy()
        self.mature(s)
        s.orders.clear()
        s.unwind_id = None
        s.inv = 60
        self.assertFalse(s._release(2_100_000, .1, 1))
        self.assertEqual(s.lim[0], 60)
        s.t_max, s.t_slip = 200, 0
        s._take(1, 10000, 2_100_000)
        self.assertEqual(len(self.sent), 1)
        self.assertFalse(s._release(2_200_000, .6, 1))
        self.assertEqual(s.release_sign, 0)
        s._take(1, 10000, 2_200_000)
        self.assertEqual(self.sent[-1].quantity, 40)

    def test_emergency_breach_preserves_parent_unwind(self):
        s = self.strategy()
        s.inv = 101
        self.assertFalse(s._release(2_000_000, -1, 1))
        self.assertEqual(self.sent, [])

    def test_supported_or_wide_spread_does_not_cross(self):
        for pred, spread in ((.1, 1), (0, 2)):
            s = self.strategy()
            self.assertFalse(self.mature(s, pred, spread))
            self.assertEqual(self.sent, [])

    def test_fill_below_cap_resets_dwell(self):
        s = self.strategy()
        s._release(1_000_000, 0, 1)
        s.orders['x'] = [-1, 10000, 50, 1, 0]
        s.on_private_order_update(PrivateOrderEvent(timestamp_us=1_500_000,order_id='x',status=OrderStatus.FILLED,filled_quantity=50,remaining_quantity=0,fill_price=10000))
        self.assertEqual(s.release_direction, 0)
        s.inv = 100
        self.assertFalse(s._release(1_600_000, 0, 1))
        self.assertFalse(s._release(2_000_000, 0, 1))


if __name__ == '__main__':
    unittest.main()
