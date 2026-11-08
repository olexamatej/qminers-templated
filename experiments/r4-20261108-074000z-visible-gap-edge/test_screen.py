"""Bounded accounting checks for the depth proxy (stdlib unittest discovery)."""
import random
import unittest

from screen import direction, episodes, sweep


class DepthAccountingTests(unittest.TestCase):
    def test_known_multilevel_execution_and_unfilled_residual(self):
        self.assertEqual(sweep([[101, 10], [102, 20], [104, 30]], 50, 1, 102), (30, 3050))
        self.assertEqual(sweep([[101, 10], [102, 20]], 15, 1, 102), (15, 1520))
        self.assertEqual(sweep([[99, 10], [98, 20]], 50, -1, 98), (30, 2950))
        self.assertEqual(sweep([], 50, -1, 98), (0, 0))

    def test_independent_per_lot_oracle_and_price_translation(self):
        rng = random.Random(74000)
        for _ in range(500):
            side = rng.choice((-1, 1))
            prices = sorted(rng.sample(range(80, 121), rng.randrange(0, 12)), reverse=side < 0)
            book = [[p, rng.randrange(1, 40)] for p in prices]
            requested = rng.randrange(0, 200)
            limit = rng.randrange(75, 125)
            eligible = [p for p, q in book for _ in range(q) if side * p <= side * limit]
            selected = eligible[:requested]
            filled, cash = sweep(book, requested, side, limit)
            self.assertEqual((filled, cash), (len(selected), sum(selected)))
            shifted = [[p + 1000, q] for p, q in book]
            self.assertEqual(sweep(shifted, requested, side, limit + 1000),
                             (filled, cash + 1000 * filled))

    def test_direction_uses_only_recent_touch_quotes(self):
        event = dict(t=100_000, bid=99, ask=100, inv=-100, pred=1, fv=-2,
                     quotes=[(50_000, 1, 99, 10), (90_000, -1, 100, 10),
                             (99_000, 1, 99, 1000), (99_000, 1, 90, 10)])
        for method in ("pred", "inventory", "quote"):
            self.assertEqual(direction(event, method), -1)

    def test_episode_cooldown_boundary(self):
        events = [dict(t=t, n20=4) for t in (0, 1, 299_999, 300_000, 600_000)]
        self.assertEqual([e["t"] for e in episodes(events, 4)], [0, 300_000, 600_000])


if __name__ == "__main__":
    unittest.main()
