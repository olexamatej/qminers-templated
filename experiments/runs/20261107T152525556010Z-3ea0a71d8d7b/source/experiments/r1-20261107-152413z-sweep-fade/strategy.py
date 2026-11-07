"""Sweep fade: rest orders DEPTH ticks behind the touch and fade sweeps that reach them.

A deep resting order fills only when an aggressive order eats through several levels. If such
sweeps overshoot and partly revert, buying DEPTH ticks below the old bid and exiting passively
REVERT ticks above our fill earns the bounce. Quotes are re-pegged only when the touch drifts more
than SLACK ticks, to keep queue priority. Exit falls back to an IOC after MAX_HOLD_US.
"""
from __future__ import annotations

from simulator.models import OrderRequest, OrderStatus, OrderType, Side
from simulator.strategy import BaseStrategy

_F = OrderStatus.FILLED
_P = OrderStatus.PARTIALLY_FILLED
_C = OrderStatus.CANCELED
_R = OrderStatus.REJECTED


class SweepFade(BaseStrategy):
    DEPTH = 4
    SLACK = 1
    SIZE = 50
    MAX_POS = 100
    REVERT = 2            # exit price = avg entry + REVERT (toward the pre-sweep price)
    MAX_HOLD_US = 3_000_000
    MAX_SPREAD = 2        # only quote deep in a normal market

    def __init__(self, **params):
        """Optional keyword overrides of class constants (runner `params`)."""
        super().__init__()
        for k, v in params.items():
            if not hasattr(type(self), k):
                raise AttributeError(k)
            setattr(self, k, v)
        self.inv = 0
        self.orders = {}      # oid -> [sign, price, remaining, kind]  kind: 'e' entry, 'x' exit, 'k' kill, 'c' canceling
        self.entry_us = 0
        self.cash_basis = 0

    def _send(self, sign, price, qty, kind, ioc=False):
        oid = self.send_order(OrderRequest(side=Side.BUY if sign > 0 else Side.SELL, price=price,
                                           quantity=qty, order_type=OrderType.IOC if ioc else OrderType.LIMIT))
        self.orders[oid] = [sign, price, qty, kind]

    def _cancel(self, pred):
        for oid, o in self.orders.items():
            if o[3] != 'c' and pred(o):
                self.cancel_order(oid)
                o[3] = 'c'

    def _has(self, kind, sign=0):
        return any(o[3] == kind and (not sign or o[0] == sign) for o in self.orders.values())

    def on_order_book_change(self, snapshot, trades):
        bids, asks = snapshot.bids, snapshot.asks
        if not bids or not asks:
            return
        b1, a1 = bids[0].price, asks[0].price
        now = snapshot.timestamp_us
        if self.inv:
            sign = 1 if self.inv > 0 else -1
            self._cancel(lambda o: o[3] == 'e')
            if now - self.entry_us > self.MAX_HOLD_US:
                if not self._has('k'):
                    self._cancel(lambda o: True)
                    self._send(-sign, b1 if sign > 0 else a1, abs(self.inv), 'k', ioc=True)
                return
            if not self._has('x') and not self._has('k'):
                avg = self.cash_basis / self.inv
                px = int(avg) + self.REVERT if sign > 0 else -int(-avg) - self.REVERT
                px = max(px, b1 + 1) if sign > 0 else min(px, a1 - 1)
                self._send(-sign, px, abs(self.inv), 'x')
            return
        if self._has('k') or self._has('x'):
            return
        if a1 - b1 > self.MAX_SPREAD:
            self._cancel(lambda o: o[3] == 'e')
            return
        for sign, touch in ((1, b1), (-1, a1)):
            want = touch - sign * self.DEPTH
            live = [o for o in self.orders.values() if o[3] == 'e' and o[0] == sign]
            if live and all(abs(o[1] - want) <= self.SLACK for o in live):
                continue
            self._cancel(lambda o, s=sign: o[3] == 'e' and o[0] == s)
            if not self._has('c', sign):
                self._send(sign, want, min(self.SIZE, self.MAX_POS), 'e')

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
