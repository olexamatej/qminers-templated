"""Order-placement momentum taker with stale-liquidity jump harvesting (Round 4).

Round 4 participants place new limit orders around a latent fair value that leads
the visible mid. After it moves, fresh orders appear at the new level (often
several ticks behind their own touch) while stale orders keep resting at the old
level until their cancel timers fire; informed IOC takers pick them off and the
mid follows over the next seconds. Resting liquidity loses on average on this
tape, so the strategy only takes.

1. Momentum. A linear forecast of the mid move over the next 0.3 s uses
   * deep inserts: new bids (asks) placed d >= 3 ticks behind the best bid (ask),
     each adding min(d - 2, 10), decayed with half-lives 0.1 s and 0.3 s, per side;
   * signed aggressive trade volume (lots / 100), half-lives 0.1 s and 0.3 s;
   * the mean price of the last two new bids and of the last two new asks minus the mid;
   * the mid change over the last second.
   When |forecast| >= TH_IN at a one-tick spread the position goes to +-MAX_POS with
   an IOC at the touch and a HOLD_US timer (re)starts; when it runs out the
   position is flattened with an IOC.

2. Jumps. Large permanent jumps are preceded by a quiet spell (few events, wide
   spread). The first new-level order is usually too far away to see, but limit
   orders never cross, so the opposite side re-quotes one tick from the stale best
   within milliseconds. When that happens while the last second had fewer than
   J_FRAC of the 60 s average event rate, the strategy sweeps the stale side with
   an IOC J_DEPTH ticks through the touch, up to J_POS lots, and after J_HOLD_US
   cuts back to MAX_POS (at most one jump trade per J_COOL_US). Holding more than
   100 lots costs 10,000 per second, which the stale prices (often tens of ticks
   off) repay many times over.

Weights and thresholds were fitted on the Round 4 public tape; fitting on its
first half alone gives nearly the same weights, which hold up on the second half.
"""

from __future__ import annotations

from collections import deque
from math import exp

from simulator.models import OrderBookSnapshot, OrderRequest, OrderStatus, OrderType, PrivateOrderEvent, Side, Trade
from simulator.strategy import BaseStrategy

_BUY = Side.BUY
_SELL = Side.SELL
_IOC = OrderType.IOC
_DONE = (OrderStatus.FILLED, OrderStatus.CANCELED, OrderStatus.REJECTED)
_LN2 = 0.6931471805599453


class FairFollow(BaseStrategy):
    MAX_POS = 100
    TH_IN = 0.63           # forecast (ticks over 0.3 s) needed to take a position
    MAX_SPREAD = 1         # enter only at this spread or tighter
    HOLD_US = 6_000_000    # flatten this long after the last supporting forecast
    SLIP = 0               # IOC limit this many ticks through the touch
    # forecast weights: deep ask/bid (0.1 s, 0.3 s), flow (0.1 s, 0.3 s), last-2 bids, last-2 asks, 1 s momentum
    W_DA1, W_DB1, W_DA3, W_DB3 = 0.0323, -0.0215, 0.0120, -0.0137
    W_F1, W_F3 = 0.1938, -0.0707
    W_LB, W_LA = 0.1835, 0.1637
    W_MOM = 0.0154
    W_C = 0.0110
    # jump harvesting (J_POS = 0 turns it off)
    J_POS = 900            # position to build into the stale side
    J_RATE = 0             # quiet spell: fewer market events than this in the last second (0 = use J_FRAC)
    J_FRAC = 0.4           # ... or fewer than this fraction of the 60 s average rate
    J_GAP = 2              # the re-quoted best must move at least this many ticks
    J_DEPTH = 10           # sweep this many ticks through the stale touch
    J_HOLD_US = 100_000    # then cut back to +-MAX_POS
    J_EXIT_SLIP = 5        # ticks through the touch for that cut
    J_COOL_US = 2_000_000  # no new jump trade within this long of the previous one

    def __init__(self) -> None:
        super().__init__()
        self.reinit()

    def reinit(self) -> None:
        self.max_id = (0, '')
        self.lb = deque(maxlen=2)
        self.la = deque(maxlen=2)
        self.da1 = self.db1 = self.da3 = self.db3 = 0.0
        self.f1 = self.f3 = 0.0
        self.t_last = 0
        self.b1 = self.a1 = 0
        self.mids = deque()       # (time, mid) over the last second
        self.events = deque()     # market event times over the last second
        self.rate = 0.0           # events per second, 60 s exponential average
        self.inv = 0
        self.orders = {}          # IOC id -> signed remaining quantity
        self.until = 0
        self.j_until = 0          # end of the jump window
        self.j_dir = 0
        self.j_last = -10**12
        self.n_jumps = 0
        self.pred = 0.0

    # ---------------------------------------------------------------- private feed
    def on_private_order_update(self, ev: PrivateOrderEvent) -> None:
        q = self.orders.get(ev.order_id)
        if q is None:
            return
        if ev.filled_quantity:
            f = ev.filled_quantity if q > 0 else -ev.filled_quantity
            self.inv += f
            self.orders[ev.order_id] = q - f
        if ev.status in _DONE:
            del self.orders[ev.order_id]

    # ---------------------------------------------------------------- public feed
    def on_order_book_change(self, snapshot: OrderBookSnapshot, trades: list[Trade]) -> None:
        now = snapshot.timestamp_us
        events = self.events
        events.append(now)
        self.rate += 1 / 60
        while events[0] <= now - 1_000_000:
            events.popleft()
        if now != self.t_last:
            dt = now - self.t_last
            self.rate *= exp(-dt / 60_000_000)
            k1 = exp(-_LN2 * dt / 100_000)
            k3 = exp(-_LN2 * dt / 300_000)
            self.da1 *= k1
            self.db1 *= k1
            self.f1 *= k1
            self.da3 *= k3
            self.db3 *= k3
            self.f3 *= k3
            self.t_last = now
        for t in trades:
            if t.taker_owner == 'market':
                v = t.quantity * 0.01
                if t.book_side == 'bid':
                    v = -v
                self.f1 += v
                self.f3 += v

        # touch and the newest market insert visible in the book
        pb, pa = self.b1, self.a1
        b1 = a1 = 0
        mx = self.max_id
        new = None
        for o in snapshot.bids:
            if o.owner == 'market':
                if not b1:
                    b1 = o.price
                k = (len(o.order_id), o.order_id)
                if k > mx:
                    mx = k
                    new = (1, o.price)
        for o in snapshot.asks:
            if o.owner == 'market':
                if not a1:
                    a1 = o.price
                k = (len(o.order_id), o.order_id)
                if k > mx:
                    mx = k
                    new = (-1, o.price)
        self.max_id = mx
        jump = 0
        if new is not None:
            s, p = new
            if s > 0:
                self.lb.append(p)
                if pb and pb - p >= 3:
                    e = min(pb - p - 2, 10)
                    self.db1 += e
                    self.db3 += e
                if pa and pb and p == pa - 1 and p - pb >= self.J_GAP:
                    jump = 1
            else:
                self.la.append(p)
                if pa and p - pa >= 3:
                    e = min(p - pa - 2, 10)
                    self.da1 += e
                    self.da3 += e
                if pa and pb and p == pb + 1 and pa - p >= self.J_GAP:
                    jump = -1
        if not b1 or not a1 or a1 <= b1:
            return
        self.b1, self.a1 = b1, a1
        mid = (a1 + b1) * 0.5
        mids = self.mids
        mids.append((now, mid))
        while len(mids) > 1 and mids[1][0] <= now - 1_000_000:
            mids.popleft()

        quiet = len(events) < (self.J_RATE or self.J_FRAC * self.rate) and now > 60_000_000
        if self.J_POS and jump and quiet and now - self.j_last >= self.J_COOL_US:
            self._jump(now, jump, pb, pa)
            return
        if self.j_until:
            if now < self.j_until:
                return
            # jump window over: cut back into the band, keep the direction as a hold
            self.j_until = 0
            self.until = now + self.HOLD_US
            tgt = self.MAX_POS if self.j_dir > 0 else -self.MAX_POS
            if abs(self.inv) > self.MAX_POS:
                self._go(tgt, b1, a1, self.J_EXIT_SLIP)
                return

        if len(self.lb) < 2 or len(self.la) < 2:
            return
        lb, la = self.lb, self.la
        pred = (self.W_DA1 * self.da1 + self.W_DB1 * self.db1 + self.W_DA3 * self.da3 + self.W_DB3 * self.db3
                + self.W_F1 * self.f1 + self.W_F3 * self.f3
                + self.W_LB * ((lb[0] + lb[1]) * 0.5 - mid) + self.W_LA * ((la[0] + la[1]) * 0.5 - mid)
                + self.W_MOM * (mid - mids[0][1]) + self.W_C)
        self.pred = pred
        tight = a1 - b1 <= self.MAX_SPREAD
        if abs(self.inv) > self.MAX_POS:
            # leftover from a jump: get back into the band first
            self._go(self.MAX_POS if self.inv > 0 else -self.MAX_POS, b1, a1, self.J_EXIT_SLIP)
        elif tight and pred >= self.TH_IN:
            self.until = now + self.HOLD_US
            self._go(self.MAX_POS, b1, a1, self.SLIP)
        elif tight and pred <= -self.TH_IN:
            self.until = now + self.HOLD_US
            self._go(-self.MAX_POS, b1, a1, self.SLIP)
        elif now >= self.until and self.inv:
            self._go(0, b1, a1, self.SLIP)

    # ---------------------------------------------------------------- execution
    def _jump(self, now, d, pb, pa):
        """Sweep the stale side (the old touch `pb`/`pa`) in direction `d`."""
        self.n_jumps += 1
        self.j_last = now
        self.j_dir = d
        self.j_until = now + self.J_HOLD_US
        q = d * self.J_POS - self.inv - sum(self.orders.values())
        if d > 0 and q > 0:
            oid = self.send_order(OrderRequest(side=_BUY, price=pa + self.J_DEPTH, quantity=q, order_type=_IOC))
            self.orders[oid] = q
        elif d < 0 and q < 0:
            oid = self.send_order(OrderRequest(side=_SELL, price=max(1, pb - self.J_DEPTH), quantity=-q,
                                               order_type=_IOC))
            self.orders[oid] = q

    def _go(self, tgt, b1, a1, slip):
        """Move to `tgt` with an IOC `slip` ticks through the touch unless an IOC is still in flight."""
        if self.orders:
            return
        q = tgt - self.inv
        if q > 0:
            oid = self.send_order(OrderRequest(side=_BUY, price=a1 + slip, quantity=q, order_type=_IOC))
            self.orders[oid] = q
        elif q < 0:
            oid = self.send_order(OrderRequest(side=_SELL, price=max(1, b1 - slip), quantity=-q, order_type=_IOC))
            self.orders[oid] = q
