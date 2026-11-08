"""Causal value of visible recent quotes; first observation is not a birth."""
from math import nan


class LiveQuotes:
    def __init__(self):
        self.high_id = -1
        self.visible_births = {}
        self.last_us = None
        self.start_us = None

    def update(self, snapshot, trades):
        now = snapshot.timestamp_us
        books = [[o for o in side if o.owner == 'market'] for side in (snapshot.bids, snapshot.asks)]
        highest = max([self.high_id] + [int(o.order_id) for side in books for o in side]
                      + [int(t.taker_order_id) for t in trades if t.taker_owner == 'market'])
        valid = books[0] and books[1] and books[1][0].price > books[0][0].price
        reset = self.last_us is None or now - self.last_us > 1_000_000 or not valid
        self.last_us = now
        if reset:
            self.visible_births.clear()
            self.high_id = highest
            self.start_us = now if valid else None
            return (nan, nan, nan, nan)
        if self.start_us is None:
            self.start_us = now
        prior_high = self.high_id
        old = self.visible_births
        current = {}
        fresh, survivor = [[], []], [[], []]
        for side, orders in enumerate(books):
            for order in orders:
                birth = old.get(order.order_id)
                if birth is None and int(order.order_id) > prior_high:
                    birth = (now, order.quantity)
                if birth is None:
                    continue
                current[order.order_id] = birth
                age = now - birth[0]
                if age <= 500_000 and birth[1] < 1000:
                    fresh[side].append(order.price)
                    if age >= 20_000:
                        survivor[side].append(order.price)
        self.high_id = highest
        self.visible_births = current
        if now - self.start_us < 500_000:
            return (nan, nan, nan, nan)
        mid = (books[0][0].price + books[1][0].price) * .5

        def center(groups):
            if min(len(g) for g in groups) < 2:
                return nan
            return .5 * sum(sum(g) / len(g) for g in groups) - mid

        f, s = center(fresh), center(survivor)
        nb, na = map(len, survivor)
        imbalance = (nb - na) / (nb + na) if min(nb, na) >= 2 else nan
        return (s, imbalance, f, s - f)
