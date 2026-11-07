"""Queue-aware, inventory-skewed market maker (development version).

Fair value = market-only midpoint + imbalance adjustment fitted on the train
window (0-3450 s of sample_v2). The reservation price subtracts an inventory
skew. Each side keeps at most one active quote, priced at the most aggressive
non-crossing tick whose edge to the reservation price is at least EDGE; an
existing quote is kept while its edge stays >= KEEP_EDGE (queue priority is
only lost when it must be). Exposure counts every unterminated order, so
inventory can never leave the penalty-free +-MAX_POS band.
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


class QueueMarketMaker(BaseStrategy):
    MAX_POS = 100
    ORDER_SIZE = 100
    MIN_SIZE = 1
    EDGE = 0.25         # required edge (ticks) to the reservation price when the spread is 1
    EDGE2 = 0.25        # ... when the spread is 2 or more
    KEEP_EDGE = 0.0
    QI_SCALE = 1.0
    MOM_W = 0.0         # weight on mid change over the last MOM_WINDOW_US
    MOM_WINDOW_US = 1_000_000
    INC_EDGE = 0.0      # extra edge (ticks) at |inv| = MAX_POS for the inventory-increasing side
    INC_POW = 1.0
    SKEW_LIN = 0.0
    SKEW_CUBE = 0.0
    MAX_DEPTH = 2
    MAX_ORDERS = 1      # active (non-cancelling) orders per side
    OVERSUB = False     # replacement ignores exposure of unconfirmed cancels (may overshoot)
    UNWIND_SLIP = 1     # ticks through the touch for the excess-inventory IOC
    FILL_GUARD = False  # on each fill, cancel same-side orders that no longer fit the band
    KEEP_BEHIND = 0     # keep live orders up to this many ticks behind the target
    WAIT_CANCEL = False  # no new order on a side while one of its cancels is unconfirmed
    TRADE_START_US = 0

    def __init__(self):
        super().__init__()
        self.inv = 0
        # order id -> [sign, price, remaining, state, kind]; state 0 pending, 1 live, 2 cancelling
        self.orders = {}
        self.fair = 0.0
        self.mid_hist = deque()
        self.b1 = 0
        self.a1 = 0
        self.unwind_id = None
        self.n_unwind = 0
        self.n_sent = 0
        self.n_cancel = 0
        self.fill_qty = {}
        self.fill_edge = {}

    # ------------------------------------------------------------------ feed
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

        qi = (bq - aq) / (bq + aq)
        if a1 - b1 == 1:
            adj = 0.096 * qi + 0.296 * qi * qi * qi
        else:
            adj = 0.521 * qi - 0.222 * qi * qi * qi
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
        self.fair = fair
        x = self.inv / self.MAX_POS
        res = fair - (self.SKEW_LIN * x + self.SKEW_CUBE * x * x * x)

        # Most aggressive non-crossing price with enough edge, at most MAX_DEPTH behind the touch.
        edge = self.EDGE if a1 - b1 == 1 else self.EDGE2
        # Edge-threshold skew: the side that grows |inventory| demands extra edge
        # (never a price improvement for the reducing side).
        xa = x if x > 0 else -x
        inc = self.INC_EDGE * xa ** self.INC_POW if self.INC_EDGE else 0.0
        e_buy = edge + (inc if x > 0 else 0.0)
        e_sell = edge + (inc if x < 0 else 0.0)
        buy = min(a1 - 1, floor(res - e_buy))
        if buy < b1 - self.MAX_DEPTH:
            buy = 0
        sell = max(b1 + 1, ceil(res + e_sell))
        if sell > a1 + self.MAX_DEPTH:
            sell = 0
        self.b1 = b1
        self.a1 = a1
        if self.inv > self.MAX_POS or -self.inv > self.MAX_POS:
            self._unwind()
        self._side(1, buy, res, b1)
        self._side(-1, sell, res, a1)

    def _unwind(self):
        """Inventory left the penalty-free band: IOC the excess through the touch."""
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
        self.orders[oid] = [sign, price, excess, 0, 9]
        self.unwind_id = oid
        self.n_unwind += 1

    def _side(self, sign, target, res, touch):
        active = 0
        cancelling = 0
        expo = 0
        keep_edge = self.KEEP_EDGE
        over = sign * self.inv >= self.MAX_POS
        for oid, o in self.orders.items():
            if o[0] != sign:
                continue
            if o[4] == 9:  # unwind IOC: exposure only
                expo += o[2]
                continue
            if o[3] == 2:
                cancelling += 1
                if not self.OVERSUB:
                    expo += o[2]
                continue
            expo += o[2]
            p = o[1]
            if over:
                pass  # at/over the limit: nothing on this side may stay
            elif target and p == target:
                active += 1
                continue
            elif target and sign * (p - target) > 0 and sign * (res - p) >= keep_edge:
                active += 1
                continue
            elif target and 0 < sign * (target - p) <= self.KEEP_BEHIND and o[3] == 1:
                active += 1
                continue
            self.cancel_order(oid)
            o[3] = 2
            cancelling += 1
            self.n_cancel += 1
            if self.OVERSUB:
                expo -= o[2]
        if not target or active >= self.MAX_ORDERS or (cancelling and self.WAIT_CANCEL):
            return
        cap = self.MAX_POS - sign * self.inv - expo
        qty = self.ORDER_SIZE if self.ORDER_SIZE < cap else cap
        if qty < self.MIN_SIZE:
            return
        oid = self.send_order(OrderRequest(side=_BUY if sign > 0 else _SELL, price=target,
                                           quantity=qty, order_type=_LIMIT))
        self.orders[oid] = [sign, target, qty, 0, sign * (target - touch)]
        self.n_sent += 1

    def _guard(self, sign):
        """After a fill: cancel newest same-side orders until worst-case inventory fits the band."""
        room = self.MAX_POS - sign * self.inv
        live = [(oid, o) for oid, o in self.orders.items() if o[0] == sign and o[3] != 2 and o[4] != 9]
        expo = sum(o[2] for _, o in live)
        while expo > room and live:
            oid, o = live.pop()
            self.cancel_order(oid)
            o[3] = 2
            self.n_cancel += 1
            expo -= o[2]

    def _cancel_all(self):
        for oid, o in self.orders.items():
            if o[3] != 2:
                self.cancel_order(oid)
                o[3] = 2
                self.n_cancel += 1

    # --------------------------------------------------------------- private
    def on_private_order_update(self, event):
        o = self.orders.get(event.order_id)
        if o is None:
            return
        status = event.status
        if status is _PART or status is _FILLED:
            q = event.filled_quantity
            self.inv += o[0] * q
            o[2] = event.remaining_quantity
            k = o[4]
            self.fill_qty[k] = self.fill_qty.get(k, 0) + q
            self.fill_edge[k] = self.fill_edge.get(k, 0.0) + o[0] * (self.fair - event.fill_price) * q
            if status is _FILLED:
                del self.orders[event.order_id]
                if event.order_id == self.unwind_id:
                    self.unwind_id = None
            if self.inv > self.MAX_POS or -self.inv > self.MAX_POS:
                self._unwind()
            if self.FILL_GUARD:
                self._guard(o[0])
        elif status is _ACCEPTED:
            if o[3] == 0:
                o[3] = 1
        elif status is _CANCELED:
            del self.orders[event.order_id]
            if event.order_id == self.unwind_id:
                self.unwind_id = None
        elif status is _REJECTED:
            if o[3] != 1:  # risk reject of a new order, or cancel of an order already gone
                del self.orders[event.order_id]
                if event.order_id == self.unwind_id:
                    self.unwind_id = None

    def stats(self):
        return {'sent': self.n_sent, 'cancels': self.n_cancel, 'unwinds': self.n_unwind,
                'fill_qty': {str(k): v for k, v in sorted(self.fill_qty.items())},
                'fill_edge_per_unit': {str(k): round(self.fill_edge[k] / v, 4)
                                       for k, v in sorted(self.fill_qty.items()) if v}}
