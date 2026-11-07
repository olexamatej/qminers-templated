"""Bounded causal signals; source is embedded verbatim in standalone strategies."""
import math


def market_top(orders):
    price = None
    quantity = 0
    for order in orders:
        if order.owner != 'market':
            continue
        if price is None:
            price = order.price
        if order.price != price:
            break
        quantity += order.quantity
    return (price, quantity) if price is not None else None


class FlowFeature:
    def __init__(self, mode='ofi', tau_us=250000):
        self.mode = mode
        self.tau_us = tau_us
        self.last_us = None
        self.previous = None
        self.total = 0.0
        self.depth = None
        self.value = 0.0
        self.impulse = 0.0

    def update(self, snapshot, trades):
        now = snapshot.timestamp_us
        dt = 0 if self.last_us is None else max(0, now-self.last_us)
        decay = math.exp(-dt/self.tau_us)
        self.last_us = now
        self.total *= decay
        bid, ask = market_top(snapshot.bids), market_top(snapshot.asks)
        self.impulse = 0.0
        if self.mode == 'trade':
            for trade in trades:
                if trade.maker_owner == 'market' and trade.taker_owner == 'market':
                    self.impulse += trade.quantity if trade.book_side == 'ask' else -trade.quantity
        if bid is None or ask is None:
            self.previous = None
            self.total += self.impulse
            self.value = 0.0
            return self.value
        b, B = bid
        a, A = ask
        if self.mode == 'ofi' and self.previous is not None:
            b0, B0, a0, A0 = self.previous
            eb = B if b > b0 else (-B0 if b < b0 else B-B0)
            ea = A0 if a > a0 else (-A if a < a0 else A0-A)
            self.impulse = eb+ea
        self.previous = (b, B, a, A)
        mean_depth = (B+A)/2
        self.depth = mean_depth if self.depth is None else decay*self.depth+(1-decay)*mean_depth
        self.total += self.impulse
        self.value = max(-10.0, min(10.0, self.total/max(1e-9,self.depth)))
        return self.value
