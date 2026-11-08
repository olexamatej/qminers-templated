"""Queue-aware market maker using the full penalty-free inventory band.

Submission candidate (re-frozen 2026-11-07 after the Round 1 public-tape check). Single file, standard library only.
Research version with every tested knob: ``qmm.py``; evidence:
wiki/analyses/arena-queue-market-maker.md.

Mechanics exploited (all from the supplied engine source):

* Penalty-free band is |inventory| <= 100, inclusive. Resting orders do not
  count, so each side may rest ``100 - side*inventory`` lots: 100/100 when
  flat and 0/200 when long 100. Every lot of the band is used.
* Market limit orders live ~0.5 s and cancel constantly, so a quote that just
  stays put drifts to the front of its FIFO queue. Quotes are therefore only
  moved when the target price changes; never re-priced for hysteresis.
* Send/cancel take 5 ms. A replacement is sent in the same callback as the
  cancel it replaces (``OVERSUB``): the old order's exposure is released
  immediately. In the rare race where both fill, inventory can exceed the
  band; the fill guard cancels same-side orders that no longer fit, and an
  IOC through the touch removes any excess at once.
* Price skew to shed inventory loses here (tested, see the evidence page):
  inventory is controlled by size (capacity) only. Fills at the touch earn
  more than the time saved by improving.

Quote rule per side: fair = market-only mid + imbalance tilt (fitted on the
first 60% of sample_v2). Post at the most
aggressive tick with (fair - price) >= EDGE (spread 1) or EDGE2 (spread >= 2),
never crossing, at most MAX_IMPROVE inside and MAX_DEPTH behind the touch.
"""

from collections import deque
from math import ceil, floor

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


class QueueMarketMaker(BaseStrategy):
    MAX_POS = 100            # penalty applies strictly above this
    ORDER_SIZE = 200         # per order; capacity is the real limit
    MAX_ORDERS = 5           # live orders per side (top-ups after partial fills)
    EDGE = 0.2               # ticks of edge vs fair required when spread == 1
    EDGE2 = 0.6              # ... when spread >= 2
    QI_SCALE = 1.0
    MOM_W = 0.0              # 1 s momentum tilt: helped sample_v2, not Round 1; off
    MOM_WINDOW_US = 1_000_000
    MAX_IMPROVE = 1          # never quote more than this inside the touch
    MAX_DEPTH = 2            # never quote more than this behind the touch
    OVERSUB = True
    FILL_GUARD = True        # on a fill, cancel same-side orders that no longer fit the band
    UNWIND_SLIP = 1
    TRADE_START_US = 0       # research harness gate; 0 in submission

    def __init__(self):
        super().__init__()
        self.inv = 0
        # order id -> [sign, price, remaining, state, kind]; state 0 sent, 1 resting, 2 cancel sent
        self.orders = {}
        self.mid_hist = deque()
        self.b1 = 0
        self.a1 = 0
        self.unwind_id = None
        self.n_sent = 0
        self.n_cancel = 0
        self.n_unwind = 0

    # ----------------------------------------------------------------- public
    def on_order_book_change(self, snapshot, trades):
        if snapshot.timestamp_us < self.TRADE_START_US:
            return
        b1 = 0
        bq = 0
        for o in snapshot.bids:
            if o.owner == 'market':
                if b1 == 0:
                    b1 = o.price
                elif o.price != b1:
                    break
                bq += o.quantity
        a1 = 0
        aq = 0
        for o in snapshot.asks:
            if o.owner == 'market':
                if a1 == 0:
                    a1 = o.price
                elif o.price != a1:
                    break
                aq += o.quantity
        if b1 == 0 or a1 == 0 or a1 <= b1:
            self._cancel_all()
            return

        spread = a1 - b1
        qi = (bq - aq) / (bq + aq)
        if spread == 1:
            adj = 0.096 * qi + 0.296 * qi * qi * qi
        else:
            adj = 0.521 * qi - 0.222 * qi * qi * qi
            if spread > 2:
                adj *= spread * 0.5
        mid = (a1 + b1) * 0.5
        fair = mid + self.QI_SCALE * adj
        if self.MOM_W:
            hist = self.mid_hist
            now = snapshot.timestamp_us
            if not hist or hist[-1][1] != mid:
                hist.append((now, mid))
            cut = now - self.MOM_WINDOW_US
            while len(hist) > 1 and hist[1][0] <= cut:
                hist.popleft()
            fair += self.MOM_W * (mid - hist[0][1])

        edge = self.EDGE if spread == 1 else self.EDGE2
        buy = min(a1 - 1, b1 + self.MAX_IMPROVE, floor(fair - edge))
        if buy < b1 - self.MAX_DEPTH:
            buy = 0
        sell = max(b1 + 1, a1 - self.MAX_IMPROVE, ceil(fair + edge))
        if sell > a1 + self.MAX_DEPTH:
            sell = 0
        self.b1 = b1
        self.a1 = a1
        if self.inv > self.MAX_POS or -self.inv > self.MAX_POS:
            self._unwind()
        self._side(1, buy, b1)
        self._side(-1, sell, a1)

    def _side(self, sign, target, touch):
        active = 0
        cancelling = 0
        expo = 0
        over = sign * self.inv >= self.MAX_POS
        for oid, o in self.orders.items():
            if o[0] != sign:
                continue
            if o[4] == _UNWIND:
                expo += o[2]
                continue
            if o[3] == 2:
                cancelling += 1
                if not self.OVERSUB:
                    expo += o[2]
                continue
            if target and o[1] == target and not over:
                active += 1
                expo += o[2]
                continue
            self.cancel_order(oid)
            o[3] = 2
            cancelling += 1
            self.n_cancel += 1
            if not self.OVERSUB:
                expo += o[2]
        if not target or active >= self.MAX_ORDERS:
            return
        cap = self.MAX_POS - sign * self.inv - expo
        qty = self.ORDER_SIZE if self.ORDER_SIZE < cap else cap
        if qty < 1:
            return
        oid = self.send_order(OrderRequest(side=_BUY if sign > 0 else _SELL, price=target,
                                           quantity=qty, order_type=_LIMIT))
        self.orders[oid] = [sign, target, qty, 0, sign * (target - touch)]
        self.n_sent += 1

    def _guard(self, sign):
        """After a fill, cancel the newest same-side orders until the worst case fits the band."""
        room = self.MAX_POS - sign * self.inv
        live = [(oid, o) for oid, o in self.orders.items()
                if o[0] == sign and o[3] != 2 and o[4] != _UNWIND]
        expo = 0
        for _, o in live:
            expo += o[2]
        while expo > room and live:
            oid, o = live.pop()
            self.cancel_order(oid)
            o[3] = 2
            self.n_cancel += 1
            expo -= o[2]

    def _cancel_all(self):
        for oid, o in self.orders.items():
            if o[3] != 2 and o[4] != _UNWIND:
                self.cancel_order(oid)
                o[3] = 2
                self.n_cancel += 1

    def _unwind(self):
        """Inventory is outside the penalty-free band: IOC the excess through the touch."""
        if self.unwind_id is not None or not self.b1:
            return
        excess = (self.inv if self.inv > 0 else -self.inv) - self.MAX_POS
        if excess <= 0:
            return
        if self.inv > 0:
            sign, price = -1, self.b1 - self.UNWIND_SLIP
        else:
            sign, price = 1, self.a1 + self.UNWIND_SLIP
        if price <= 0:
            return
        oid = self.send_order(OrderRequest(side=_BUY if sign > 0 else _SELL, price=price,
                                           quantity=excess, order_type=_IOC))
        self.orders[oid] = [sign, price, excess, 0, _UNWIND]
        self.unwind_id = oid
        self.n_unwind += 1

    # ---------------------------------------------------------------- private
    def on_private_order_update(self, event):
        oid = event.order_id
        o = self.orders.get(oid)
        if o is None:
            return
        status = event.status
        if status is _PART or status is _FILLED:
            self.inv += o[0] * event.filled_quantity
            o[2] = event.remaining_quantity
            if status is _FILLED:
                del self.orders[oid]
                if oid == self.unwind_id:
                    self.unwind_id = None
            if self.inv > self.MAX_POS or -self.inv > self.MAX_POS:
                self._unwind()
            if self.FILL_GUARD:
                self._guard(o[0])
        elif status is _ACCEPTED:
            if o[3] == 0:
                o[3] = 1
        elif status is _CANCELED:
            del self.orders[oid]
            if oid == self.unwind_id:
                self.unwind_id = None
        elif status is _REJECTED:
            # Risk reject of a new order, or a cancel that found nothing resting.
            # A rejected cancel of a still-resting order cannot occur (cancels are
            # sent after their order, so they activate after it).
            if o[3] != 1:
                del self.orders[oid]
                if oid == self.unwind_id:
                    self.unwind_id = None

    def stats(self):
        return {'sent': self.n_sent, 'cancels': self.n_cancel, 'unwinds': self.n_unwind,
                'open_orders': len(self.orders), 'inventory': self.inv}
