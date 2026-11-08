import importlib.util
from pathlib import Path
import unittest

from simulator.models import BookOrderView, OrderBookSnapshot, OrderType, Side
from unittest.mock import Mock

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('action_policy', HERE / 'strategy.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class PolicyTest(unittest.TestCase):
    def model(self, mode=1, value=1):
        return module.HybridTakeReplace(AV_MODE=mode, AV_MU=[0]*11, AV_SCALE=[1]*11,
                                       AV_BETA=[value]+[0]*11)

    def test_model_validation(self):
        with self.assertRaises(ValueError):
            module.HybridTakeReplace(AV_MODE=1)
        with self.assertRaises(ValueError):
            module.HybridTakeReplace(AV_MODE=1, AV_MU=[0]*11, AV_SCALE=[0]*11, AV_BETA=[0]*12)
        with self.assertRaises(ValueError):
            self.model(value=float('nan'))

    def test_warmup_margin_and_reversal(self):
        for mode, value, elapsed, active in [(1, 1, 61, True), (1, .5, 61, False),
                (1, 1, 59, False), (-1, 1, 61, False), (-1, -1, 61, True)]:
            with self.subTest(mode=mode, value=value, elapsed=elapsed):
                s = self.model(mode, value)
                s.av_origin = 0
                s.av_now = elapsed * 1_000_000
                s.inv = 100
                s.av_depth = (100, 200, 3, 0)
                s._av_decide()
                self.assertEqual(s.av_until > s.av_now, active)

    def test_pending_aggressive_order_blocks_intervention(self):
        s = self.model()
        s.inv = 100
        s.av_depth = (100, 200, 3, 0)
        s.orders['pending'] = [-1, 100, 100, 0, 8]
        self.assertIsNone(s._av_inputs())

    def test_flatten_buy_sell_and_no_duplicate(self):
        for inv in (-100, 100):
            s = self.model()
            s.inv = inv
            s.av_origin = 0
            s.send_order = Mock(return_value='flatten')
            snapshot = OrderBookSnapshot(61_000_000,
                [BookOrderView('1', Side.BUY, 100, 1000, 'market')],
                [BookOrderView('2', Side.SELL, 103, 1000, 'market')])
            s.on_order_book_change(snapshot, [])
            self.assertEqual(s.n_flat, 1)
            order = s.send_order.call_args.args[0]
            self.assertEqual(order.side, Side.BUY if inv < 0 else Side.SELL)
            self.assertEqual(order.order_type, OrderType.IOC)
            self.assertEqual(order.quantity, 100)
            s.on_order_book_change(snapshot, [])
            self.assertEqual(s.send_order.call_count, 1)


if __name__ == '__main__':
    unittest.main()
