"""Queue-position expected-value maker (experiment r2-20261107-201000z-queue-value-mm).

New quoting decision (not derived from the HB family's forecast/edge rule). The order-level public snapshot
lists individual resting orders in FIFO order, including our own (`owner='user'`), so for every one of our
resting orders we know exactly how many lots are ahead of it at its price. Queue position is the scarce
resource in this tape: a probe that joins a newly formed touch usually lands within tens of lots
(mean time-to-first-fill 0.24 s, 65% fill rate) while an order left deep in a stale level waits ~3x longer
(0.68 s) and is filled exactly when the level breaks.

Every order (existing or about to be sent) is scored by the expected value of holding it:

    EV = P(fill before the level breaks) * capture - adverse-selection cost      [ticks per lot]

    P(fill)  = P_REACH**d * exp(-A / A_SCALE),  A = lots ahead of us at that price,
               d = ticks behind the touch (a level behind the touch must first be reached).
    capture  = s*(fair - p) + CAP_HALF, i.e. one filled lot valued against our causal fair value
               (fair = mid + K_QI*qi + K_QI3*qi^3 - INV_SKEW*inv, all online quantities).
    adverse  = ADV * (1 + ADV_ASYM * max(0, -s*qi))  -- fills against the prevailing imbalance are the
               picked-off ones.
    wait     = A / rate, with `rate` the EWMA depletion rate (lots/s) of that level; a keep is rejected when
               the expected wait exceeds WAIT_MAX_S.

Policy: chase a newly formed touch immediately (best queue), keep positive-EV orders even when the price runs
a little way from them (queue priority has value), cancel orders whose queue went deep or whose imbalance
turned against them, and re-join when the level refreshes. Inventory is capped at MAX_POS with an IOC unwind.
All statistics are causal (past events only) and reset with the instance, i.e. per walk-forward fold.
"""

from math import exp

from simulator.models import OrderRequest, OrderStatus, OrderType, Side
from simulator.strategy import BaseStrategy

_BUY = Side.BUY
_SELL = Side.SELL
_LIMIT = OrderType.LIMIT
_IOC = OrderType.IOC
_PART = OrderStatus.PARTIALLY_FILLED
_FILLED = OrderStatus.FILLED
_ACCEPTED = OrderStatus.ACCEPTED
_CANCELED = OrderStatus.CANCELED
_REJECTED = OrderStatus.REJECTED
_UNWIND = 9


class QueueValueMM(BaseStrategy):
    # ---- sizing / risk -------------------------------------------------------
    MAX_POS = 50            # penalty-free band is +-100; stay inside it with room for in-flight orders
    ORDER_SIZE = 50
    MAX_ORDERS = 2          # resting limit orders per side
    UNWIND_SLIP = 1
    # ---- fair value ----------------------------------------------------------
    K_QI = 0.10             # fair = mid + K_QI*qi + K_QI3*qi**3 - INV_SKEW*inv
    K_QI3 = 0.30
    INV_SKEW = 0.002        # ticks per lot of inventory
    # ---- expected value of a resting order -----------------------------------
    CAP_HALF = 0.5          # ticks credited to a filled lot for the eventual spread capture
    A_SCALE = 900.0         # lots ahead at which P(fill before break) falls to 1/e
    P_REACH = 0.5           # probability the touch reaches a level d ticks behind it within the horizon
    MAX_DEPTH = 1           # candidate levels behind the touch considered when joining (0 = touch only)
    ADV = 0.10              # adverse-selection cost per filled lot at neutral imbalance (ticks)
    ADV_ASYM = 1.5          # extra adverse cost when the imbalance runs against the filled side
    WAIT_MAX_S = 3.0        # cancel an at-touch order expected to wait longer than this
    DEPTH_KEEP = 1          # keep a stale order at most this many ticks behind the touch
    RATE_TAU_US = 1_500_000  # EWMA time constant of the level depletion rate (lots/s)
    RATE_MIN = 1.0          # treat the depletion rate as unknown below this (lots/s)

    def __init__(self):
        super().__init__()
        self.inv = 0
        self.orders = {}        # oid -> [sign, price, remaining, state, kind]; state 0 sent, 1 resting, 2 cancel sent
        self.ahead = {}         # our oid -> lots ahead of it at its price (from the last snapshot)
        self.qty = {1: {}, -1: {}}      # side -> {price: market qty} for the first few levels
        self.rate = {1: 0.0, -1: 0.0}   # EWMA depletion rate of the tracked level (lots/s)
        self.rate_t = {1: 0, -1: 0}
        self.lvl = {1: 0, -1: 0}        # market qty at the tracked level
        self.lvl_p = {1: 0, -1: 0}
        self.b1 = 0
        self.a1 = 0
        self.mid = 0.0
        self.fair = 0.0
        self.qi = 0.0
        self.spread = 1
        self.unwind_id = None
        self.n_sent = 0
        self.n_cancel = 0
        self.n_deep = 0
        self.n_adv = 0
        self.n_stale = 0
        self.n_unwind = 0

    # ------------------------------------------------------------- parsing
    def _parse_side(self, book, sign):
        """Fill self.qty[sign] with market quantity per price for the first levels; return the touch and its qty.

        Also records, per our own order id, how many lots are ahead of it at its price (FIFO order of the
        snapshot list means everything listed before us at the same price has priority over us).
        """
        qty = self.qty[sign]
        qty.clear()
        touch = 0
        tq = 0
        levels = 0
        run = 0
        lvl = 0
        for o in book:
            p = o.price
            if p != lvl:
                lvl = p
                run = 0
                levels += 1
            near = levels <= self.MAX_DEPTH + 2
            if not touch and o.owner == 'market':
                touch = p
            if o.owner == 'market':
                if near:
                    qty[p] = qty.get(p, 0) + o.quantity
                run += o.quantity
            elif o.order_id not in self.ahead:
                self.ahead[o.order_id] = run
            if p == touch and o.owner == 'market':
                tq += o.quantity
        return touch, tq

    # ------------------------------------------------------------- depletion rate
    def _update_rate(self, sign, now, price, q):
        """EWMA of how fast the tracked level loses market lots (trades + cancels), in lots/s."""
        if self.lvl_p[sign] != price:
            self.lvl_p[sign] = price
            self.lvl[sign] = q
            self.rate_t[sign] = now
            return
        dt = now - self.rate_t[sign]
        dq = self.lvl[sign] - q
        if dt > 0 and dq > 0:
            tau = self.RATE_TAU_US
            a = dt / (dt + tau)
            self.rate[sign] += a * (dq * 1e6 / dt - self.rate[sign])
            self.rate_t[sign] = now
        self.lvl[sign] = q

    # ------------------------------------------------------------- main callback
    def on_order_book_change(self, snapshot, trades):
        now = snapshot.timestamp_us
        self.ahead.clear()
        b1, bq = self._parse_side(snapshot.bids, 1)
        a1, aq = self._parse_side(snapshot.asks, -1)
        if not b1 or not a1 or a1 <= b1:
            self._cancel_all()
            return
        self.b1, self.a1 = b1, a1
        mid = (a1 + b1) * 0.5
        self.mid = mid
        self.spread = a1 - b1
        qi = (bq - aq) / (bq + aq)
        self.qi = qi
        fair = mid + self.K_QI * qi + self.K_QI3 * qi * qi * qi
        if self.INV_SKEW:
            fair -= self.INV_SKEW * self.inv
        self.fair = fair
        self._update_rate(1, now, b1, bq)
        self._update_rate(-1, now, a1, aq)

        if self.unwind_id is None and (self.inv > self.MAX_POS or -self.inv > self.MAX_POS):
            self._unwind()

        self._manage(1, b1)
        self._manage(-1, a1)

    # ------------------------------------------------------------- per-side policy
    def _ev(self, sign, price, ahead, dist):
        """Expected value in ticks per lot of holding an order at `price` with `ahead` lots ahead of it."""
        capture = sign * (self.fair - price) + self.CAP_HALF
        pfill = exp(-ahead / self.A_SCALE)
        if dist > 0:
            pfill *= self.P_REACH ** dist
        qi_w = self.qi
        adv = self.ADV * (1.0 + self.ADV_ASYM * (max(0.0, -sign * qi_w)))
        return pfill * capture - adv

    def _manage(self, sign, touch):
        kill = []
        live_qty = 0
        active = 0
        for oid, o in self.orders.items():
            if o[0] != sign or o[3] == 2 or o[4] == _UNWIND:
                continue
            a = self.ahead.get(oid)
            if a is None:                      # still in flight: reserve capacity, judge it later
                live_qty += o[2]
                active += 1
                continue
            dist = sign * (touch - o[1])
            if dist < 0:                       # we are better than the touch (should not happen) -> keep
                bad = False
            elif dist == 0:
                r = self.rate[sign]
                wait = a / r if r > self.RATE_MIN else 1e9
                ev = self._ev(sign, o[1], a, 0)
                bad = wait > self.WAIT_MAX_S or ev <= 0.0
                if bad:
                    if wait > self.WAIT_MAX_S:
                        self.n_deep += 1
                    else:
                        self.n_adv += 1
            else:
                bad = dist > self.DEPTH_KEEP or self._ev(sign, o[1], a, dist) <= 0.0
                if bad:
                    self.n_stale += 1
            if bad:
                kill.append(oid)
            else:
                live_qty += o[2]
                active += 1
        for oid in kill:
            self.cancel_order(oid)
            self.orders[oid][3] = 2
            self.n_cancel += 1
        if active >= self.MAX_ORDERS:
            return
        room = self.MAX_POS - sign * self.inv - live_qty
        qty = self.ORDER_SIZE if self.ORDER_SIZE < room else room
        if qty < 1:
            return
        qm = self.qty[sign]
        best_p = 0
        best_ev = 0.0
        for d in range(self.MAX_DEPTH + 1):
            p = touch - sign * d if sign > 0 else touch + d
            if p <= 0 or (sign > 0 and p >= self.a1) or (sign < 0 and p <= self.b1):
                continue
            a = qm.get(p, 0)                   # a new order joins behind everything visible at that price
            ev = self._ev(sign, p, a, d)
            if ev > best_ev:
                best_ev = ev
                best_p = p
        if not best_p:
            return
        oid = self.send_order(OrderRequest(side=_BUY if sign > 0 else _SELL, price=best_p,
                                           quantity=qty, order_type=_LIMIT))
        self.orders[oid] = [sign, best_p, qty, 0, 0]
        self.n_sent += 1

    def _cancel_all(self):
        for oid, o in self.orders.items():
            if o[3] != 2 and o[4] != _UNWIND:
                self.cancel_order(oid)
                o[3] = 2
                self.n_cancel += 1

    def _unwind(self):
        if self.unwind_id is not None or not self.b1:
            return
        excess = (self.inv if self.inv > 0 else -self.inv) - self.MAX_POS
        if excess <= 0:
            return
        sign, price = (-1, self.b1 - self.UNWIND_SLIP) if self.inv > 0 else (1, self.a1 + self.UNWIND_SLIP)
        if price <= 0:
            return
        oid = self.send_order(OrderRequest(side=_BUY if sign > 0 else _SELL, price=price,
                                           quantity=excess, order_type=_IOC))
        self.orders[oid] = [sign, price, excess, 0, _UNWIND]
        self.unwind_id = oid
        self.n_unwind += 1

    # ------------------------------------------------------------- private feed
    def on_private_order_update(self, event):
        oid = event.order_id
        o = self.orders.get(oid)
        if o is None:
            return
        s = event.status
        if s is _PART or s is _FILLED:
            self.inv += o[0] * event.filled_quantity
            o[2] = event.remaining_quantity
            if s is _FILLED:
                del self.orders[oid]
                if oid == self.unwind_id:
                    self.unwind_id = None
            if self.inv > self.MAX_POS or -self.inv > self.MAX_POS:
                self._unwind()
        elif s is _ACCEPTED:
            if o[3] == 0:
                o[3] = 1
        elif s is _CANCELED:
            self.orders.pop(oid, None)
            if oid == self.unwind_id:
                self.unwind_id = None
        elif s is _REJECTED:
            if o[3] != 1:
                self.orders.pop(oid, None)
                if oid == self.unwind_id:
                    self.unwind_id = None

    def stats(self):
        return {'sent': self.n_sent, 'cancels': self.n_cancel, 'deep': self.n_deep, 'adv': self.n_adv,
                'stale': self.n_stale, 'unwinds': self.n_unwind, 'open': len(self.orders), 'inv': self.inv}
