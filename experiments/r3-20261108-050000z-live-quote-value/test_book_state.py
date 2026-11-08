import math
import unittest
from book_state import LiveQuotes
from simulator.models import BookOrderView, OrderBookSnapshot, Side


def snapshot(t, fresh=True, wall=False):
    bids = [BookOrderView('1', Side.BUY, 100, 20, 'market')]
    asks = [BookOrderView('2', Side.SELL, 103, 20, 'market')]
    if fresh:
        bids += [BookOrderView(str(i), Side.BUY, 99, 1000 if wall else 20, 'market') for i in (3, 4)]
        asks += [BookOrderView(str(i), Side.SELL, 105, 20, 'market') for i in (5, 6)]
    bids += [BookOrderView('own', Side.BUY, 99, 10000, 'user')]
    return OrderBookSnapshot(t, bids, asks)


class BookStateTest(unittest.TestCase):
    def test_survival_and_disappearance(self):
        d = LiveQuotes()
        d.update(snapshot(0, False), [])
        d.update(snapshot(500_000, False), [])
        immediate = d.update(snapshot(501_000), [])
        self.assertTrue(math.isnan(immediate[0]))
        self.assertEqual(immediate[2], .5)
        self.assertEqual(d.update(snapshot(521_000), []), (.5, 0., .5, 0.))
        d.update(snapshot(530_000, False), [])
        self.assertTrue(math.isnan(d.update(snapshot(540_000), [])[0]))

    def test_initial_book_and_walls_are_not_fresh_value(self):
        d = LiveQuotes()
        d.update(snapshot(0), [])
        self.assertTrue(all(math.isnan(v) for v in d.update(snapshot(500_000), [])))
        d = LiveQuotes()
        d.update(snapshot(0, False), [])
        d.update(snapshot(500_000, False), [])
        d.update(snapshot(501_000, wall=True), [])
        self.assertTrue(math.isnan(d.update(snapshot(521_000, wall=True), [])[0]))

    def test_prefix_outputs_do_not_depend_on_later_book(self):
        prefix = [snapshot(0, False), snapshot(500_000, False), snapshot(501_000), snapshot(521_000)]
        a, b = LiveQuotes(), LiveQuotes()
        left = [a.update(s, []) for s in prefix]
        right = [b.update(s, []) for s in prefix + [snapshot(600_000, False)]]
        for x, y in zip(left, right):
            for u, v in zip(x, y):
                self.assertTrue(u == v or (math.isnan(u) and math.isnan(v)))


if __name__ == '__main__':
    unittest.main()
