import math
import unittest
from book_state import sweep, geometry
from simulator.models import BookOrderView, OrderBookSnapshot, Side


class GeometryTest(unittest.TestCase):
    def test_sweep_prices_and_missing_quantity(self):
        asks = [BookOrderView('1', Side.SELL, 101, 50, 'market'),
                BookOrderView('2', Side.SELL, 105, 100, 'market')]
        self.assertEqual(sweep(asks, 1, 100), (2., 0.))
        self.assertEqual(sweep(asks, 1, 200), (7., .25))

    def test_own_orders_and_symmetry(self):
        bids = [BookOrderView('1', Side.BUY, 100, 100, 'market'),
                BookOrderView('2', Side.BUY, 96, 1000, 'market')]
        asks = [BookOrderView('3', Side.SELL, 101, 100, 'market'),
                BookOrderView('4', Side.SELL, 105, 1000, 'market')]
        before = geometry(OrderBookSnapshot(1000, bids, asks))
        asks.insert(0, BookOrderView('own', Side.SELL, 100, 10000, 'user'))
        self.assertEqual(before, (0., 0., 0., 0.))
        self.assertEqual(geometry(OrderBookSnapshot(1001, bids, asks)), before)
        self.assertTrue(all(math.isnan(x) for x in geometry(OrderBookSnapshot(1002, [], asks))))


if __name__ == '__main__':
    unittest.main()
