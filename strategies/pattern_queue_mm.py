"""Pattern queue MM: PatternJumpBet plus calm-market quoting driven by queue size and age.

Everything from strategies/pattern_jump_bet.py is unchanged (MM = False reproduces it).
The new piece quotes passively while the market is calm and nothing else is active
(65% of the time, otherwise idle).

ROUND4_STATISTICS.md: resting orders are cancelled after lognormal lifetimes (median
~0.3 s). Fresh orders are placed around the current hidden price, so an old queue is
weaker than its size suggests. On the public tape, the next mid move is predicted
out of sample at 66.7% by
    z = MM_W_Q * (log(1+Qb) - log(1+Qa)) + MM_W_AGE * (log(1+Ab) - log(1+Aa)),
where Q is the market quantity at the best price and A its quantity-weighted mean age
in ms, versus 62.8% for queue sizes alone. Survival-weighting the queues by the
lifetime law added nothing beyond age.

Quote the bid only when the price is likely to rise (p_up >= MM_P), and the ask only
when it is likely to fall. Our quote then sits on the side that is not about to be run
over, and its fills tend to be followed by a favourable move. Quotes are MM_Q lots at
the best price, inventory stays within +-MM_MAX, and a position is crossed out when the
model turns against it by MM_EXIT.

Public-tape result: no gain. With MM = False the file reproduces 891,321. With quoting at
the best price: 886.8-890.9k over MM_P 0.6-0.8, MM_EXIT 0-0.35 and MM_Q 20-50. Only about
84 extra fills, because a favoured side means a big queue and we join at its back.
Quoting one tick inside a 2-3 tick spread fills more often but still loses: 881-890k.
The prediction is real, but a 0.5-tick mid move cannot pay the spread as a taker, and
the passive fills it can get are too few or adversely selected.
"""

from __future__ import annotations

from collections import deque
from math import exp, log

from simulator.models import OrderBookSnapshot, OrderRequest, OrderStatus, OrderType, PrivateOrderEvent, Side, Trade
from simulator.strategy import BaseStrategy

_BUY = Side.BUY
_SELL = Side.SELL
_IOC = OrderType.IOC
_LIMIT = OrderType.LIMIT
_DONE = (OrderStatus.FILLED, OrderStatus.CANCELED, OrderStatus.REJECTED)
_LN2 = 0.6931471805599453


class PatternQueueMM(BaseStrategy):
    MAX_POS = 100
    SLIP = 1                    # ticks beyond the touch allowed for our IOCs
    # regime detection
    QUIET_RATE = 250            # market events in the last second below this => pre-jump quiet
    RECOVER_RATE = 330          # quiet ends when the rate is back above this ...
    REENTRY_US = 0              # ... then wait this long before new follow entries (IOC flow surges right after)
    WARMUP_US = 3_000_000
    VOL_HL_US = 3_000_000       # half-life of the |d mid| accumulator
    TURB_VOL = 2.5              # ticks/s of mid movement above which the market counts as turbulent
    FLATTEN_ON_QUIET = True
    # follow signal (lean)
    LEAN_HL_US = 150_000
    LEAN_CLIP = 10
    LEAN_MIN_N = 0.5
    LADDER_FILTER = True        # drop ladder-bot orders (2 ms chains) from the lean
    TH_IN = 1.2
    HOLD_US = 5_000_000
    EXIT_LEAN = -0.5            # leave a hold early once the lean has fallen back to this (None = off)
    MAX_SPREAD = 1              # only enter when the spread is at most this
    LADDER_TURB_US = 5_000_000  # a ladder-bot chain also marks the market turbulent for this long (0 = off)
    # periodic executor: same-side 160-lot IOC children exactly 500 ms apart
    EXEC = True
    EXEC_QTY = 160
    EXEC_PERIOD_US = 500_000
    EXEC_MIN = 3                # children seen before joining the executor
    EXEC_GRACE_US = 20_000      # a child later than this past its slot ends the episode
    # stale snipe
    SNIPE = True
    SNIPE_J = 8                 # new order this far beyond the quiet's reference touch marks a jump
    SNIPE_MARGIN = 3            # only hit stale orders at least this much better than the new level
    SNIPE_HOLD_US = 500_000     # keep the sniped position this long before flattening
    # jump bet
    JB_POS = 100                # lots to bet on the predicted jump side (0 = off); above 100 see docstring
    JB_WIN_US = 300_000         # quiet detector: new orders seen in this trailing window ...
    JB_QUIET_N = 25             # ... below this count => quiet started (normal ~54, quiet ~16)
    JB_REARM_N = 45             # re-arm the detector once the count is back above this
    JB_PRE_US = 300_000         # count new-order volume from this long before detection ...
    JB_DECIDE_US = 2_500_000    # ... until this long after it, then bet (jump expected at ~2.74 s)
    JB_END_US = 3_300_000       # unwind by this long after detection even without a jump
    JB_MIN_Q = 0                # only count new orders at least this large
    JB_TH = 0.0                 # minimum |log(bid volume / ask volume)| to bet
    JB_SLIP = 5                 # ticks through the touch when building the bet
    JB_JUMP = 8                 # mid move from the decision point that counts as the jump
    JB_HOLD_US = 300_000        # keep the bet this long after the jump
    JB_EXIT_SLIP = 5            # ticks through the touch when unwinding above MAX_POS
    # calm-market quoting
    MM = True
    MM_W_Q = 0.394              # weight on log queue-size imbalance (fitted on the public tape)
    MM_W_AGE = -0.34            # weight on log mean-age imbalance (ms)
    MM_P = 0.7                  # quote a side only when the model favours it this much
    MM_EXIT = 0.2               # cross out a position once p turns against it by this much
    MM_Q = 20                   # lots per quote
    MM_MAX = 100                # inventory band for quoting
    MM_UNSEEN_AGE_US = 1_000_000    # age assumed for orders never seen being inserted
    MM_MAX_SPREAD = 1           # quote only at this spread or tighter ...
    MM_IMPROVE = False          # ... and, if wider than 1, one tick inside it (first in the queue)

    def __init__(self) -> None:
        super().__init__()
        self.max_id = ''
        self.b1 = self.a1 = 0
        self.mid = 0.0
        self.t_last = 0
        self.events: deque[int] = deque()
        self.vol = 0.0
        self.sb = self.nb = self.sa = self.na = 0.0
        self.lean = 0.0
        self.last_new = None       # (t, side, price, batch size, lean contribution or 0)
        self.ladder_until = 0
        self.ex_side = 0
        self.ex_n = 0
        self.ex_last = 0
        self.inv = 0
        self.orders: dict[str, list] = {}     # id -> [signed remaining, is_ioc, price, cancel sent]
        self.target = 0
        self.until = 0
        self.quiet = False
        self.ref_b = self.ref_a = 0
        self.block_until = 0
        self.snipe_until = 0
        self.sniped = False
        self.seen: dict[str, int] = {}                      # market order id -> first-seen time
        self.seen_prune = 0
        self.newq: deque[tuple[int, int, int]] = deque()    # (time, side, quantity) of new orders
        self.ins: deque[int] = deque()                      # times of new orders in the last JB_WIN_US
        self.jb_armed = True
        self.jb_det = 0
        self.jb_dir = 0
        self.jb_ref = 0.0
        self.jb_exit = 0
        self.jb_dead = 0

    # ---------------------------------------------------------------- private feed
    def on_private_order_update(self, ev: PrivateOrderEvent) -> None:
        o = self.orders.get(ev.order_id)
        if o is None:
            return
        if ev.filled_quantity:
            f = ev.filled_quantity if o[0] > 0 else -ev.filled_quantity
            self.inv += f
            o[0] -= f
        if ev.status in _DONE:
            del self.orders[ev.order_id]

    # ---------------------------------------------------------------- public feed
    def on_order_book_change(self, snapshot: OrderBookSnapshot, trades: list[Trade]) -> None:
        now = snapshot.timestamp_us
        pb, pa = self.b1, self.a1

        # decay the accumulators
        dt = now - self.t_last
        if dt:
            self.vol *= exp(-_LN2 * dt / self.VOL_HL_US)
            k = exp(-_LN2 * dt / self.LEAN_HL_US)
            self.sb *= k
            self.nb *= k
            self.sa *= k
            self.na *= k
            self.t_last = now

        # event clock
        ev = self.events
        ev.append(now)
        lim = now - 1_000_000
        while ev[0] < lim:
            ev.popleft()
        rate = len(ev)

        # market best prices and the newest market order (ids are consecutive integers)
        b1 = a1 = 0
        mx = self.max_id
        new = None
        for o in snapshot.bids:
            if o.owner == 'market':
                if not b1:
                    b1 = o.price
                oid = o.order_id
                if len(oid) > len(mx) or (len(oid) == len(mx) and oid > mx):
                    mx = oid
                    new = (1, o.price, o.quantity)
                    self.seen[oid] = now
        for o in snapshot.asks:
            if o.owner == 'market':
                if not a1:
                    a1 = o.price
                oid = o.order_id
                if len(oid) > len(mx) or (len(oid) == len(mx) and oid > mx):
                    mx = oid
                    new = (-1, o.price, o.quantity)
                    self.seen[oid] = now
        self.max_id = mx

        nq = self.newq
        ins = self.ins
        if new is not None:
            nq.append((now, new[0], new[2]))
            ins.append(now)
        lim = now - 4_000_000
        while nq and nq[0][0] < lim:
            nq.popleft()
        lim = now - self.JB_WIN_US
        while ins and ins[0] < lim:
            ins.popleft()
        if self.JB_POS and now >= self.WARMUP_US:
            n_ins = len(ins)
            if self.jb_armed and n_ins < self.JB_QUIET_N:
                self.jb_armed = False
                self.jb_det = now
            elif not self.jb_armed and n_ins > self.JB_REARM_N and now > self.jb_det + self.JB_END_US:
                self.jb_armed = True

        # lean: how far behind its own touch each new order is posted
        if new is not None and pb and pa:
            s, p, q = new
            last = self.last_new
            if (self.LADDER_FILTER and last is not None and s == last[1] and p == last[2] - s
                    and abs(now - last[0] - 2000) <= 1 and 0.6 * last[3] <= q <= 1.67 * last[3]):
                # ladder bot member: 2 ms after the previous order, one tick further out,
                # similar size. No directional information, so undo the first member too.
                if last[4]:
                    k = exp(-_LN2 * (now - last[0]) / self.LEAN_HL_US)
                    if s > 0:
                        self.sb -= last[4] * k
                        self.nb -= k
                    else:
                        self.sa -= last[4] * k
                        self.na -= k
                self.last_new = (now, s, p, last[3], 0)
                self.ladder_until = now + self.LADDER_TURB_US
            else:
                if s > 0:
                    d = pb - p
                    d = -1 if d < -1 else (self.LEAN_CLIP if d > self.LEAN_CLIP else d)
                    self.sb += d
                    self.nb += 1.0
                else:
                    d = p - pa
                    d = -1 if d < -1 else (self.LEAN_CLIP if d > self.LEAN_CLIP else d)
                    self.sa += d
                    self.na += 1.0
                self.last_new = (now, s, p, q, d if d else 1e-9)

        # periodic executor: market taker fills on one side every EXEC_PERIOD_US
        if trades and self.EXEC:
            filled = side = 0
            for t in trades:
                if t.taker_owner == 'market':
                    filled += t.quantity
                    side = 1 if t.book_side == 'ask' else -1
            if filled and filled <= self.EXEC_QTY:
                gap = now - self.ex_last
                if self.ex_n and side == self.ex_side and abs(gap - self.EXEC_PERIOD_US) <= 2:
                    self.ex_n += 1
                    self.ex_last = now
                elif filled == self.EXEC_QTY and (not self.ex_n or gap > self.EXEC_PERIOD_US + 2):
                    self.ex_side, self.ex_n, self.ex_last = side, 1, now
        if self.ex_n and now > self.ex_last + self.EXEC_PERIOD_US + self.EXEC_GRACE_US:
            self.ex_n = 0

        if not b1 or not a1 or a1 <= b1:
            return
        self.b1, self.a1 = b1, a1
        mid = (a1 + b1) * 0.5
        if self.mid:
            dm = abs(mid - self.mid)
            self.vol += dm if dm < 20 else 20
        self.mid = mid

        if now < self.WARMUP_US:
            return

        # ---------------- jump bet
        if self.jb_det and not self.jb_dir and now >= self.jb_det + self.JB_DECIDE_US:
            det, self.jb_det = self.jb_det, 0
            if now < det + self.JB_END_US:
                lo = det - self.JB_PRE_US
                bv = av = 0
                for t, s, q in self.newq:
                    if t >= lo and q >= self.JB_MIN_Q:
                        if s > 0:
                            bv += q
                        else:
                            av += q
                x = log((bv + 1) / (av + 1))
                if x and abs(x) >= self.JB_TH:
                    self.jb_dir = 1 if x > 0 else -1
                    self.jb_ref = mid
                    self.jb_exit = 0
                    self.jb_dead = det + self.JB_END_US
        if self.jb_dir:
            if not self.jb_exit and abs(mid - self.jb_ref) >= self.JB_JUMP:
                self.jb_exit = now + self.JB_HOLD_US
            if (self.jb_exit and now >= self.jb_exit) or now >= self.jb_dead:
                self.jb_dir = 0
            else:
                self._go(self.jb_dir * self.JB_POS, b1, a1, self.JB_POS, self.JB_SLIP)
                return

        # ---------------- jump protocol
        if rate < self.QUIET_RATE:
            if not self.quiet:
                self.quiet = True
                self.ref_b, self.ref_a = pb or b1, pa or a1
                self.sniped = False
                self.target = 0
                self.until = 0
            if self.SNIPE and not self.sniped and new is not None:
                self._snipe(now, new, snapshot)
            if now < self.snipe_until:
                return
            if self.FLATTEN_ON_QUIET or self.sniped:
                self._go(0, b1, a1)
            return
        if self.quiet and rate >= self.RECOVER_RATE:
            self.quiet = False
            self.block_until = now + self.REENTRY_US
        if now < self.snipe_until:
            return

        # ---------------- turbulence follow
        lean = 0.0
        if self.nb > self.LEAN_MIN_N and self.na > self.LEAN_MIN_N:
            lean = self.sa / self.na - self.sb / self.nb       # > 0: asks posted deeper => price going up
        self.lean = lean
        turb = self.vol * _LN2 * 1e6 / self.VOL_HL_US >= self.TURB_VOL or now < self.ladder_until
        if turb and not self.quiet and now >= self.block_until and a1 - b1 <= self.MAX_SPREAD:
            if lean >= self.TH_IN:
                self.target = self.MAX_POS
                self.until = now + self.HOLD_US
            elif lean <= -self.TH_IN:
                self.target = -self.MAX_POS
                self.until = now + self.HOLD_US
        x = self.EXIT_LEAN
        if x is not None and self.target and (lean if self.target > 0 else -lean) <= x:
            self.until = 0
        if now >= self.until:
            self.target = 0
        tgt = self.target
        if not tgt and self.ex_n >= self.EXEC_MIN:
            tgt = self.ex_side * self.MAX_POS       # ride the periodic executor while it keeps printing
        if self.MM and not tgt and not turb and not self.quiet and a1 - b1 <= self.MM_MAX_SPREAD:
            self._mm(now, snapshot, b1, a1)
            return
        self._go(tgt, b1, a1)

    # ---------------------------------------------------------------- actions
    def _snipe(self, now, new, snapshot):
        """Sweep stale orders still priced better than the new level a fresh order revealed."""
        s, p = new[0], new[1]
        if s > 0 and p <= self.ref_b - self.SNIPE_J:        # bid far below the old bids: jump down
            lvl = p + self.SNIPE_MARGIN
            stale = sum(o.quantity for o in snapshot.bids if o.owner == 'market' and o.price >= lvl)
            q = min(stale, self.MAX_POS + self.inv - self._open(-1))
            if q > 0:
                oid = self.send_order(OrderRequest(side=_SELL, price=lvl, quantity=q, order_type=_IOC))
                self.orders[oid] = [-q, True, 0, False]
                self.sniped = True
        elif s < 0 and p >= self.ref_a + self.SNIPE_J:      # ask far above the old asks: jump up
            lvl = p - self.SNIPE_MARGIN
            stale = sum(o.quantity for o in snapshot.asks if o.owner == 'market' and o.price <= lvl)
            q = min(stale, self.MAX_POS - self.inv - self._open(1))
            if q > 0:
                oid = self.send_order(OrderRequest(side=_BUY, price=lvl, quantity=q, order_type=_IOC))
                self.orders[oid] = [q, True, 0, False]
                self.sniped = True
        if self.sniped:
            self.snipe_until = now + self.SNIPE_HOLD_US

    def _open(self, sign):
        """Open quantity on one side (+1 buys, -1 sells), as a positive number."""
        return sum(abs(o[0]) for o in self.orders.values() if (o[0] > 0) == (sign > 0) and o[0])

    def _mm(self, now, snapshot, b1, a1):
        """Calm-market quoting on the side the queue-size/age model favours."""
        if now > self.seen_prune:
            keep = {o.order_id for o in snapshot.bids} | {o.order_id for o in snapshot.asks}
            self.seen = {k: v for k, v in self.seen.items() if k in keep}
            self.seen_prune = now + 10_000_000
        seen = self.seen
        dflt = now - self.MM_UNSEEN_AGE_US
        qb = ab = 0
        for o in snapshot.bids:
            if o.price != b1:
                break
            if o.owner == 'market':
                qb += o.quantity
                ab += o.quantity * (now - seen.get(o.order_id, dflt))
        qa = aa = 0
        for o in snapshot.asks:
            if o.price != a1:
                break
            if o.owner == 'market':
                qa += o.quantity
                aa += o.quantity * (now - seen.get(o.order_id, dflt))
        if not qb or not qa:
            self._go(0, b1, a1)
            return
        z = (self.MM_W_Q * (log(1 + qb) - log(1 + qa))
             + self.MM_W_AGE * (log(1 + ab / qb / 1000) - log(1 + aa / qa / 1000)))
        p = 1 / (1 + exp(-z))
        inv = self.inv
        # cross out a position the model has turned against
        if (inv > 0 and p <= 0.5 - self.MM_EXIT) or (inv < 0 and p >= 0.5 + self.MM_EXIT):
            self._go(0, b1, a1)
            return
        if any(o[1] for o in self.orders.values()):
            return                                  # an IOC is in flight
        want_b = p >= self.MM_P and inv + self.MM_Q <= self.MM_MAX
        want_a = p <= 1 - self.MM_P and inv - self.MM_Q >= -self.MM_MAX
        pb, pa = b1, a1
        if self.MM_IMPROVE and a1 - b1 >= 2:
            pb, pa = b1 + 1, a1 - 1
        have_b = have_a = False
        for oid, o in self.orders.items():
            if o[3]:
                continue
            buy = o[0] > 0
            if (buy and want_b and o[2] == pb and not have_b) or (not buy and want_a and o[2] == pa and not have_a):
                if buy:
                    have_b = True
                else:
                    have_a = True
                continue
            self.cancel_order(oid)
            o[3] = True
        if want_b and not have_b:
            oid = self.send_order(OrderRequest(side=_BUY, price=pb, quantity=self.MM_Q, order_type=_LIMIT))
            self.orders[oid] = [self.MM_Q, False, pb, False]
        if want_a and not have_a:
            oid = self.send_order(OrderRequest(side=_SELL, price=pa, quantity=self.MM_Q, order_type=_LIMIT))
            self.orders[oid] = [-self.MM_Q, False, pa, False]

    def _go(self, tgt, b1, a1, cap=0, slip=-1):
        """Move inventory to `tgt` (within +-cap, default MAX_POS) with one IOC at a time."""
        if self.orders:
            for oid, o in self.orders.items():
                if not o[1] and not o[3]:
                    self.cancel_order(oid)
                    o[3] = True
            return
        cap = cap or self.MAX_POS
        if slip < 0:
            slip = self.JB_EXIT_SLIP if abs(self.inv) > self.MAX_POS else self.SLIP
        q = tgt - self.inv
        if q > 0:
            q = min(q, max(cap, -self.inv) - self.inv)
            if q > 0:
                oid = self.send_order(OrderRequest(side=_BUY, price=a1 + slip, quantity=q, order_type=_IOC))
                self.orders[oid] = [q, True, 0, False]
        elif q < 0:
            q = min(-q, max(cap, self.inv) + self.inv)
            if q > 0:
                oid = self.send_order(OrderRequest(side=_SELL, price=b1 - slip, quantity=q, order_type=_IOC))
                self.orders[oid] = [-q, True, 0, False]
