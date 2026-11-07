"""Causal online book/flow features, O(1) per public callback.

The same class is pasted verbatim into the standalone alpha strategy so offline fit
and online inference compute identical features. Units: prices in ticks, time in us.

Feature vector (FEATURES order):
  qi1    L1 queue imbalance (B-A)/(B+A), market orders only
  qi3    imbalance over the 3 best price levels per side
  spread best ask - best bid
  micro  qi1 * spread / 2 (weighted-mid offset from mid)
  ofi    event L1 OFI (Cont sign convention), exp-decayed (half-life 1 s), / EMA L1 depth
  flow   signed market-market traded volume (+ aggressive buy), decayed 1 s, / EMA L1 depth
  dev1   mid - time-weighted EMA(mid, tau 1 s)
  dev5   mid - time-weighted EMA(mid, tau 5 s)
"""

from math import exp

FEATURES = ('qi1', 'qi3', 'spread', 'micro', 'ofi', 'flow', 'dev1', 'dev5')
HALF_LIFE_US = 1_000_000.0
DEPTH_TAU_US = 10_000_000.0
LN2 = 0.6931471805599453


def _levels(orders, count):
    """Aggregate market-owned orders (best first) into up to `count` (price, qty) levels."""
    levels = []
    for order in orders:
        if order.owner != 'market':
            continue
        if levels and levels[-1][0] == order.price:
            levels[-1][1] += order.quantity
        elif len(levels) == count:
            break
        else:
            levels.append([order.price, order.quantity])
    return levels


class FeatureState:
    def __init__(self):
        self.ts = None
        self.bid = self.ask = None
        self.bq = self.aq = 0
        self.qi3 = 0.0
        self.mid = None
        self.ofi = 0.0
        self.flow = 0.0
        self.depth = None
        self.ema1 = self.ema5 = None

    def ready(self):
        return self.mid is not None and self.depth

    def _decay(self, dt):
        if dt <= 0:
            return
        k = exp(-LN2 * dt / HALF_LIFE_US)
        self.ofi *= k
        self.flow *= k
        self.depth += (1.0 - exp(-dt / DEPTH_TAU_US)) * ((self.bq + self.aq) / 2 - self.depth)
        self.ema1 += (1.0 - exp(-dt / 1_000_000.0)) * (self.mid - self.ema1)
        self.ema5 += (1.0 - exp(-dt / 5_000_000.0)) * (self.mid - self.ema5)

    def update(self, ts, snapshot, trades):
        """Advance to ts (holding the previous state over the gap), then apply the new snapshot."""
        if self.ts is not None and self.mid is not None:
            self._decay(ts - self.ts)
        self.ts = ts
        bids = _levels(snapshot.bids, 3)
        asks = _levels(snapshot.asks, 3)
        for trade in trades:
            if trade.taker_owner == 'market' and trade.maker_owner == 'market':
                self.flow += trade.quantity if trade.book_side == 'ask' else -trade.quantity
        if not bids or not asks or bids[0][0] >= asks[0][0]:
            return
        bid, bq, ask, aq = bids[0][0], bids[0][1], asks[0][0], asks[0][1]
        if self.bid is not None:
            e = 0
            if bid >= self.bid:
                e += bq
            if bid <= self.bid:
                e -= self.bq
            if ask <= self.ask:
                e -= aq
            if ask >= self.ask:
                e += self.aq
            self.ofi += e
        self.bid, self.bq, self.ask, self.aq = bid, bq, ask, aq
        sb = sum(level[1] for level in bids)
        sa = sum(level[1] for level in asks)
        self.qi3 = (sb - sa) / (sb + sa)
        self.mid = (bid + ask) / 2
        if self.depth is None:
            self.depth = (bq + aq) / 2
            self.ema1 = self.ema5 = self.mid

    def vector(self, ts=None):
        """Features as of ts (>= last update), decaying flows without mutating state."""
        dt = 0 if ts is None else ts - self.ts
        k = exp(-LN2 * dt / HALF_LIFE_US) if dt > 0 else 1.0
        e1 = self.ema1 + (1.0 - exp(-dt / 1_000_000.0)) * (self.mid - self.ema1) if dt > 0 else self.ema1
        e5 = self.ema5 + (1.0 - exp(-dt / 5_000_000.0)) * (self.mid - self.ema5) if dt > 0 else self.ema5
        qi1 = (self.bq - self.aq) / (self.bq + self.aq)
        spread = self.ask - self.bid
        return (qi1, self.qi3, spread, qi1 * spread / 2, self.ofi * k / self.depth,
                self.flow * k / self.depth, self.mid - e1, self.mid - e5)
