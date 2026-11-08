import importlib.util
from pathlib import Path
import unittest
from unittest.mock import Mock

from simulator.models import BookOrderView, OrderBookSnapshot, OrderType, Side

spec = importlib.util.spec_from_file_location('collapse_strategy', Path(__file__).with_name('strategy.py'))
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class GuardTest(unittest.TestCase):
    def test_flatten_only_when_both_sides_are_thin_and_spread_wide(self):
        for enabled, depth, spread, inventory, expected in [
            (1000, 1000, 3, 100, True), (1000, 1000, 3, -100, True),
            (0, 1000, 3, 100, False), (1000, 1001, 3, 100, False),
            (1000, 1000, 2, 100, False), (1000, 1000, 3, 0, False),
        ]:
            with self.subTest(enabled=enabled, depth=depth, spread=spread, inventory=inventory):
                strategy = module.HybridTakeReplace(THIN_GUARD=enabled)
                strategy.inv = inventory
                strategy.send_order = Mock(return_value='sent')
                strategy.now_us = Mock(return_value=1_000_000)
                snapshot = OrderBookSnapshot(1_000_000,
                    [BookOrderView('1', Side.BUY, 100, depth, 'market'),
                     BookOrderView('user', Side.BUY, 100, 2000, 'user')],
                    [BookOrderView('2', Side.SELL, 100 + spread, 1000, 'market')])
                strategy.on_order_book_change(snapshot, [])
                self.assertEqual(strategy.n_flat, int(expected))
                if expected:
                    order = strategy.send_order.call_args.args[0]
                    self.assertEqual(order.quantity, 100)
                    self.assertEqual(order.side, Side.SELL if inventory > 0 else Side.BUY)
                    self.assertEqual(order.order_type, OrderType.IOC)
                    strategy.on_order_book_change(snapshot, [])
                    self.assertEqual(strategy.send_order.call_count, 1)


if __name__ == '__main__':
    unittest.main()
