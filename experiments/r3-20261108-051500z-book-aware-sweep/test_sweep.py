import unittest
from strategy import HybridTakeReplace
from simulator.models import BookOrderView, Side, OrderType


class SweepTest(unittest.TestCase):
    def strategy(self, sign=1, mode=1):
        s = HybridTakeReplace(SWEEP_MODE=mode)
        s.sweep_edge = 2.1
        side = Side.SELL if sign > 0 else Side.BUY
        book = [BookOrderView(str(i), side, 100 + sign*d, q, 'market')
                for i, (d, q) in enumerate([(0, 40), (1, 60), (2, 200), (4, 1000)])]
        if sign > 0:
            s.sweep_asks = book
        else:
            s.sweep_bids = book
        return s, book

    def test_planner_uses_only_needed_affordable_visible_levels(self):
        for sign in (1, -1):
            s, book = self.strategy(sign)
            self.assertEqual(s._sweep_price(sign, 100, 30), 100)
            self.assertEqual(s._sweep_price(sign, 100, 100), 100 + sign)
            self.assertEqual(s._sweep_price(sign, 100, 200), 100 + 2*sign)
            self.assertEqual(s._sweep_price(sign, 100, 500), 100 + 2*sign)
            s.sweep_edge = .99
            self.assertEqual(s._sweep_price(sign, 100, 200), 100)
            s.sweep_edge = 4
            book.insert(0, BookOrderView('own', book[0].side, 100, 1000, 'user'))
            self.assertEqual(s._sweep_price(sign, 100, 100), 100 + sign)

    def test_controls_and_invalid_mode(self):
        for mode, expected in [(2, 102), (3, 101)]:
            s, _ = self.strategy(mode=mode)
            self.assertEqual(s._sweep_price(1, 100, 1), expected)
        with self.assertRaises(ValueError):
            HybridTakeReplace(SWEEP_MODE=4)

    def test_order_size_pending_take_and_ioc_type_remain_parent_rules(self):
        for mode in (0, 1, 2, 3):
            s, _ = self.strategy(mode=mode)
            sent = []
            s.send_order = lambda request: sent.append(request) or 'take'
            s.inv = -50
            s.t_max, s.t_slip = 200, 0
            s._take(1, 100, 1000)
            self.assertEqual(len(sent), 1)
            self.assertEqual(sent[0].quantity, 150)
            self.assertEqual(sent[0].order_type, OrderType.IOC)
            self.assertEqual(sent[0].price, {0:100, 1:102, 2:102, 3:101}[mode])
            s._take(1, 100, 2000)
            self.assertEqual(len(sent), 1)
            self.assertEqual(s.last_take_us, 1000)


if __name__ == '__main__':
    unittest.main()
