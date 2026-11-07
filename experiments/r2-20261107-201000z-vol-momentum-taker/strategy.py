"""Volatility-regime momentum taker (r2-20261107-201000z-vol-momentum-taker).

Standalone strategy built from strategies/template_strategy.py, not from HB5.

Mechanism (all features causal, computed from data strictly at or before the
callback; state is cold per walk-forward fold):
  * vol  = RMS of 1 s market-mid changes over the trailing VOL_WIN_S seconds.
           In the high-vol regime (vol >= VOL_ON) passive spread capture is
           adversely selected (see r2-20261107-185500z-vol-regime-params),
           while IOC takes keep positive 1-30 s markouts.
  * signal = mid change over the trailing MOM_WIN_S seconds, confirmed by the
           signed aggressive market trade flow (Trade.book_side 'ask' =
           aggressive buy) over the same window. Entry when
           |mom| >= ENTRY_TICKS and the flow sign agrees and |flow| >= FLOW_MIN.
  * Entries are IOC at the touch in the signal direction, sized so the position
           never exceeds +-POS (<= 100, penalty-free band), at most QUI lots per
           IOC, re-sent while the signal persists.
  * Exits: trailing stop TRAIL ticks from the best exit-side touch seen since
           entry, or HOLD_S timeout, or a confirmed signal reversal. Exits are a
           single IOC of the whole position at the touch. Flat otherwise.

Inventory is updated exactly once per private fill event; in-flight IOC
exposure is tracked so concurrent entries cannot overshoot POS. All order
actions carry the simulator's 5 ms latency; we never place resting orders.
"""

from math import sqrt

from simulator.models import OrderRequest, OrderStatus, OrderType, Side
from simulator.strategy import BaseStrategy

_BUY = Side.BUY
_SELL = Side.SELL
_IOC = OrderType.IOC
_PART = OrderStatus.PARTIALLY_FILLED
_FILLED = OrderStatus.FILLED
_CANCELED = OrderStatus.CANCELED
_REJECTED = OrderStatus.REJECTED


class VolMomentumTaker(BaseStrategy):
    # --- tunables (class constants; overridden per sweep config) ---
    VOL_ON = 2.5          # trailing RMS of 1 s mid changes (ticks) to arm momentum
    VOL_WIN_S = 30        # trailing vol window, seconds
    MOM_WIN_S = 10        # momentum / flow measurement window, seconds
    ENTRY_TICKS = 6       # |mid change over MOM_WIN_S| to enter, ticks
    FLOW_MIN = 50         # signed aggressive market lots required in the same direction
    POS = 60              # absolute position target (<= 100)
    QUI = 60              # max lots per entry IOC
    TRAIL = 0             # trailing stop distance from best exit-side touch, ticks (0 = off)
    HOLD_S = 60           # max hold time before a flat exit, seconds
    TP = 0                # take-profit ticks above the entry mark (0 = off)
    DIR = 0               # 0 = both directions, 1 = long only, -1 = short only

    def __init__(self):
        super().__init__()
        self.inv = 0
        # oid -> [sign, remaining, is_exit]; pending exposure is kept in self.pend
        self.orders = {}
        self.pend = [0, 0]            # in-flight remaining lots: index 0 buy, 1 sell
        self.exit_pending = 0         # sign of an exit IOC in flight (0 = none)
        self.entry_start = -1         # us when the current position's entry began
        self.cost = 0                 # signed notional of open fills (avg entry mark proxy)
        self.peak = None              # best exit-side touch seen since entry
        # 1 s mid samples: (s_t seconds, s_m mid), pointer for the momentum base
        self.sec = -1
        self.last_mid = 0.0
        self.s_t = []
        self.s_m = []
        self.mom_i = 0
        # 1 s mid changes for the trailing RMS: (v_t seconds, v_d change)
        self.v_t = []
        self.v_d = []
        self.v_sq = 0.0
        self.v_i = 0
        # cumulative signed aggressive market flow events: (f_t us, f_c lots)
        self.f_t = [-1]
        self.f_c = [0]
        self.cuf = 0
        self.f_i = 0

    # ------------------------------------------------------------- public feed
    def on_order_book_change(self, snapshot, trades):
        now = snapshot.timestamp_us
        b1 = 0
        for o in snapshot.bids:
            if o.owner == 'market':
                b1 = o.price
                break
        a1 = 0
        for o in snapshot.asks:
            if o.owner == 'market':
                a1 = o.price
                break

        if trades:
            cuf = self.cuf
            for t in trades:
                if t.taker_owner == 'market':
                    cuf += t.quantity if t.book_side == 'ask' else -t.quantity
            self.cuf = cuf
            self.f_t.append(now)
            self.f_c.append(cuf)

        if b1 and a1:
            self.last_mid = (a1 + b1) * 0.5
        mid = self.last_mid

        sec = now // 1_000_000
        if sec != self.sec:
            self.sec = sec
            s_t = self.s_t
            if s_t:
                self.v_t.append(sec)
                self.v_d.append(mid - self.s_m[-1])
                self.v_sq += (mid - self.s_m[-1]) ** 2
            s_t.append(sec)
            self.s_m.append(mid)

        # trailing RMS of the 1 s changes over VOL_WIN_S
        v_t = self.v_t
        v_i = self.v_i
        n = len(v_t)
        cut = sec - self.VOL_WIN_S
        while v_i < n and v_t[v_i] <= cut:
            d = self.v_d[v_i]
            self.v_sq -= d * d
            v_i += 1
        self.v_i = v_i
        cnt = n - v_i
        vol = sqrt(self.v_sq / cnt) if cnt >= 10 else 0.0
        if v_i > 120:
            del v_t[:v_i - 1]
            del self.v_d[:v_i - 1]
            self.v_i = 1
            # keep one sample before the window edge; recompute sum of squares
            self.v_sq = 0.0
            for d in self.v_d[1:]:
                self.v_sq += d * d

        # momentum: mid change vs the sample at least MOM_WIN_S old
        s_t = self.s_t
        mi = self.mom_i
        n = len(s_t)
        cut = sec - self.MOM_WIN_S
        while mi + 1 < n and s_t[mi + 1] <= cut:
            mi += 1
        self.mom_i = mi
        mom = 0.0
        if s_t[mi] <= cut:
            mom = mid - self.s_m[mi]
        if mi > 1000:
            k = mi - 1
            del s_t[:k]
            del self.s_m[:k]
            self.mom_i = 1

        # signed aggressive flow over the same window
        w_us = self.MOM_WIN_S * 1_000_000
        f_t = self.f_t
        fi = self.f_i
        n = len(f_t)
        cut_us = now - w_us
        while fi + 1 < n and f_t[fi + 1] <= cut_us:
            fi += 1
        self.f_i = fi
        flow = self.cuf - self.f_c[fi]
        if fi > 5000:
            k = fi - 1
            del f_t[1:k]
            del self.f_c[1:k]
            self.f_i = 2

        # momentum signal (0 = none)
        sig = 0
        if vol >= self.VOL_ON:
            if (mom >= self.ENTRY_TICKS and 0 < flow and flow >= self.FLOW_MIN
                    and self.DIR >= 0):
                sig = 1
            elif (mom <= -self.ENTRY_TICKS and 0 > flow and flow <= -self.FLOW_MIN
                    and self.DIR <= 0):
                sig = -1

        # exits first; entry mark = average fill price of the open position
        if self.inv > 0 and b1:
            if self.peak is None or b1 > self.peak:
                self.peak = b1
            entry = self.cost / self.inv
            if (self.exit_pending == 0
                    and ((self.TRAIL and self.peak - b1 >= self.TRAIL)
                         or (self.TP and b1 - entry >= self.TP)
                         or (self.entry_start >= 0 and now - self.entry_start >= self.HOLD_S * 1_000_000)
                         or sig == -1)):
                self._send(-1, b1, self.inv, True, now)
        elif self.inv < 0 and a1:
            if self.peak is None or a1 < self.peak:
                self.peak = a1
            entry = self.cost / -self.inv
            if (self.exit_pending == 0
                    and ((self.TRAIL and a1 - self.peak >= self.TRAIL)
                         or (self.TP and entry - a1 >= self.TP)
                         or (self.entry_start >= 0 and now - self.entry_start >= self.HOLD_S * 1_000_000)
                         or sig == 1)):
                self._send(1, a1, -self.inv, True, now)

        # entries while the signal persists and no exit is in flight
        if sig and self.exit_pending == 0:
            if sig > 0 and a1:
                room = self.POS - (self.inv + self.pend[0])
                qty = self.QUI if self.QUI < room else room
                if qty >= 1:
                    if self.entry_start < 0:
                        self.entry_start = now
                    self._send(1, a1, qty, False, now)
            elif sig < 0 and b1:
                room = self.POS - (-self.inv + self.pend[1])
                qty = self.QUI if self.QUI < room else room
                if qty >= 1:
                    if self.entry_start < 0:
                        self.entry_start = now
                    self._send(-1, b1, qty, False, now)

        if self.inv == 0 and not self.orders and self.exit_pending == 0:
            self.entry_start = -1
            self.peak = None
            self.cost = 0

    def _send(self, sign, price, qty, is_exit, now):
        if qty < 1 or price <= 0:
            return
        oid = self.send_order(OrderRequest(side=_BUY if sign > 0 else _SELL, price=price,
                                           quantity=qty, order_type=_IOC))
        self.orders[oid] = [sign, qty, is_exit]
        self.pend[0 if sign > 0 else 1] += qty
        if is_exit:
            self.exit_pending = sign

    # ----------------------------------------------------------- private feed
    def on_private_order_update(self, event):
        o = self.orders.get(event.order_id)
        if o is None:
            return
        sign, remaining, is_exit = o
        idx = 0 if sign > 0 else 1
        status = event.status
        if status is _PART or status is _FILLED:
            new_rem = event.remaining_quantity
            self.pend[idx] -= (remaining - new_rem)
            o[1] = new_rem
            self.inv += sign * event.filled_quantity
            self.cost += sign * event.filled_quantity * (event.fill_price or 0)
            if status is _FILLED:
                self.pend[idx] -= new_rem
                del self.orders[event.order_id]
                if is_exit:
                    self.exit_pending = 0
        elif status is _CANCELED or status is _REJECTED:
            self.pend[idx] -= remaining
            del self.orders[event.order_id]
            if is_exit:
                self.exit_pending = 0
