"""Wall pennying: quote one tick in front of a very large resting order and use it as a backstop.

Snapshots list individual orders, so a single large market order ("wall") near the touch is visible.
We buy at wall_price + 1 (never above the best bid), then offer our position out passively at
entry + TP ticks. If the wall shrinks below WALL_KEEP of its size, disappears, or we hold longer than
MAX_HOLD_US, we exit with an IOC at the touch. Mirrored for walls on the ask side.
"""
from __future__ import annotations

from simulator.models import OrderRequest, OrderStatus, OrderType, Side
from simulator.strategy import BaseStrategy

_F = OrderStatus.FILLED
_P = OrderStatus.PARTIALLY_FILLED
_C = OrderStatus.CANCELED
_R = OrderStatus.REJECTED


class WallPenny(BaseStrategy):
    WALL_MIN = 150        # lots in one market order to count as a wall
    WALL_KEEP = 0.5       # exit when wall remaining < WALL_KEEP * size at entry
    MAX_LEVEL = 3         # wall must be within this many ticks of the touch
    SIZE = 20
    MAX_POS = 100
    TP = 1                # take-profit ticks from average entry
    MAX_HOLD_US = 5_000_000

    def __init__(self, **params):
        """Optional keyword overrides of class constants (runner `params`)."""
        super().__init__()
        for k, v in params.items():
            if not hasattr(type(self), k):
                raise AttributeError(k)
            setattr(self, k, v)
        self.inv = 0
        self.orders = {}      # oid -> [sign, price, remaining, kind]  kind: 'e' entry, 'x' exit, 'k' kill
        self.wall = None      # (sign, order_id, size_at_entry) protecting current entry/position
        self.entry_us = 0
        self.cash_basis = 0   # sum of signed fill notionals for current position

    def _send(self, sign, price, qty, kind, ioc=False):
        oid = self.send_order(OrderRequest(side=Side.BUY if sign > 0 else Side.SELL, price=price,
                                           quantity=qty, order_type=OrderType.IOC if ioc else OrderType.LIMIT))
        self.orders[oid] = [sign, price, qty, kind]

    def _cancel(self, pred):
        for oid, o in self.orders.items():
            if o[3] != 'c' and pred(o):
                self.cancel_order(oid)
                o[3] = 'c'

    def _has(self, kind):
        return any(o[3] == kind for o in self.orders.values())

    def on_order_book_change(self, snapshot, trades):
        bids, asks = snapshot.bids, snapshot.asks
        if not bids or not asks:
            return
        b1, a1 = bids[0].price, asks[0].price
        now = snapshot.timestamp_us
        # Locate the tracked wall, if any.
        alive = 0
        if self.wall:
            sign, wid, wsz = self.wall
            for o in (bids if sign > 0 else asks):
                if o.order_id == wid:
                    alive = o.quantity
                    break
        if self.inv:
            sign = 1 if self.inv > 0 else -1
            self._cancel(lambda o: o[3] == 'e')
            broken = not self.wall or alive < self.WALL_KEEP * self.wall[2] or now - self.entry_us > self.MAX_HOLD_US
            if broken:
                if not self._has('k'):
                    self._cancel(lambda o: True)
                    self._send(-sign, b1 if sign > 0 else a1, abs(self.inv), 'k', ioc=True)
                return
            if not self._has('x') and not self._has('k'):
                avg = self.cash_basis / self.inv
                px = int(avg) + self.TP if sign > 0 else -int(-avg) - self.TP
                px = max(px, b1 + 1) if sign > 0 else min(px, a1 - 1)
                self._send(-sign, px, abs(self.inv), 'x')
            return
        if self._has('k') or self._has('x'):
            return
        # Flat: keep at most one entry order, in front of the biggest wall near the touch.
        best = None
        for sign, side in ((1, bids), (-1, asks)):
            touch = b1 if sign > 0 else a1
            for o in side:
                if abs(o.price - touch) > self.MAX_LEVEL:
                    break
                if o.owner == 'market' and o.quantity >= self.WALL_MIN and (best is None or o.quantity > best[2]):
                    best = (sign, o, o.quantity)
        if best is None:
            self.wall = None
            self._cancel(lambda o: o[3] == 'e')
            return
        sign, w, _ = best
        px = min(w.price + 1, b1) if sign > 0 else max(w.price - 1, a1)
        if px == w.price:   # wall itself is the touch with a 1-tick spread: no room in front
            self._cancel(lambda o: o[3] == 'e')
            self.wall = None
            return
        if self.wall and self.wall[1] == w.order_id and any(o[3] == 'e' and o[1] == px for o in self.orders.values()):
            return
        self._cancel(lambda o: o[3] == 'e')
        self.wall = (sign, w.order_id, w.quantity)
        self.entry_us = now
        self._send(sign, px, self.SIZE, 'e')

    def on_private_order_update(self, event):
        o = self.orders.get(event.order_id)
        if o is None:
            return
        st = event.status
        if st is _F or st is _P:
            q = event.filled_quantity
            if self.inv == 0:
                self.entry_us = event.timestamp_us
            self.inv += o[0] * q
            self.cash_basis += o[0] * q * event.fill_price
            if self.inv == 0:
                self.cash_basis = 0
            o[2] = event.remaining_quantity
            if st is _F:
                del self.orders[event.order_id]
        elif st is _C or st is _R:
            del self.orders[event.order_id]
