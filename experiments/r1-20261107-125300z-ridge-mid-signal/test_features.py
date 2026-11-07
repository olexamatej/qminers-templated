"""Feature contract: per-price aggregation, own-order exclusion, Cont OFI signs, flow sign."""

import unittest
from types import SimpleNamespace as O

from features import FeatureState, _levels


def book(bids, asks, own=()):
    view = lambda side: [O(price=p, quantity=q, owner='market') for p, q in side]
    return O(bids=[O(price=p, quantity=q, owner='user') for p, q in own] + view(bids), asks=view(asks))


def trade(side, qty, taker='market'):
    return O(quantity=qty, book_side=side, taker_owner=taker, maker_owner='market')


class FeatureTests(unittest.TestCase):
    def test_levels_aggregate_by_price_and_skip_user(self):
        orders = [O(price=10, quantity=5, owner='user'), O(price=10, quantity=2, owner='market'),
                  O(price=10, quantity=3, owner='market'), O(price=9, quantity=1, owner='market'),
                  O(price=8, quantity=4, owner='market'), O(price=7, quantity=9, owner='market')]
        self.assertEqual(_levels(orders, 3), [[10, 5], [9, 1], [8, 4]])

    def test_ofi_signs_follow_cont(self):
        cases = [  # (new bid, bq, new ask, aq) after (100, 10, 102, 20) -> expected OFI
            ((101, 4, 102, 20), 4),        # bid up: +B
            ((100, 15, 102, 20), 5),       # bid same: B - B0
            ((99, 7, 102, 20), -10),       # bid down: -B0
            ((100, 10, 101, 6), -6),       # ask down: -A
            ((100, 10, 102, 25), -5),      # ask same: A0 - A
            ((100, 10, 103, 8), 20),       # ask up: +A0
        ]
        for (bid, bq, ask, aq), expected in cases:
            s = FeatureState()
            s.update(0, book([(100, 10)], [(102, 20)]), [])
            s.update(0, book([(bid, bq)], [(ask, aq)]), [])
            self.assertEqual(s.ofi, expected, (bid, bq, ask, aq))

    def test_own_orders_do_not_change_imbalance_and_flow_sign(self):
        s = FeatureState()
        s.update(0, book([(100, 10)], [(101, 30)], own=[(101, 50)]), [trade('ask', 3), trade('bid', 1),
                                                                     trade('ask', 9, taker='user')])
        qi1, *_ , = s.vector()
        self.assertAlmostEqual(qi1, -0.5)
        self.assertEqual(s.flow, 2)
        self.assertEqual(s.mid, 100.5)

    def test_decay_halves_flow_after_one_half_life(self):
        s = FeatureState()
        s.update(0, book([(100, 10)], [(101, 10)]), [trade('ask', 8)])
        flow0 = s.vector(0)[5]
        self.assertAlmostEqual(s.vector(1_000_000)[5], flow0 / 2)


if __name__ == '__main__':
    unittest.main()
