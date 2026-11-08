"""Diagnostic probe, not a candidate: follow large market IOCs with our own IOC, hold HOLD_US, exit with an IOC that
crosses the spread. Trigger = executed lots per market taker id in `trades` (what a strategy can see).
Only acts when flat with nothing pending; |inventory| <= QTY <= 100."""
from __future__ import annotations
from simulator.models import OrderRequest, OrderStatus, OrderType, Side
from simulator.strategy import BaseStrategy

X = 300          # executed-lots trigger
MIN_LEVELS = 0   # require the IOC to have swept at least this many extra price levels
QTY = 50
HOLD_US = 1_000_000
SLIP = 0         # entry IOC this many ticks through the touch


class ProbeFollow(BaseStrategy):
    def __init__(self) -> None:
        super().__init__()
        self.inv = 0
        self.pending = {}      # oid -> sign
        self.exit_at = None
        self.n_entry = 0

    def on_order_book_change(self, snapshot, trades) -> None:
        now = snapshot.timestamp_us
        b1 = next((o.price for o in snapshot.bids if o.owner == 'market'), 0)
        a1 = next((o.price for o in snapshot.asks if o.owner == 'market'), 0)
        if not b1 or not a1:
            return
        if self.exit_at is not None and now >= self.exit_at and self.inv and not self.pending:
            s = -1 if self.inv > 0 else 1
            oid = self.send_order(OrderRequest(side=Side.BUY if s > 0 else Side.SELL, price=(a1 + 5) if s > 0 else max(1, b1 - 5),
                                               quantity=abs(self.inv), order_type=OrderType.IOC))
            self.pending[oid] = s
            return
        if self.inv or self.pending or not trades:
            return
        agg = {}
        for tr in trades:
            if tr.taker_owner != 'market':
                continue
            a = agg.setdefault(tr.taker_order_id, [0, tr.book_side, tr.price, tr.price])
            a[0] += tr.quantity
            a[2] = min(a[2], tr.price)
            a[3] = max(a[3], tr.price)
        best = None
        for q, bs, lo, hi in agg.values():
            if q >= X and hi - lo >= MIN_LEVELS and (best is None or q > best[0]):
                best = (q, bs)
        if best is None:
            return
        s = 1 if best[1] == 'ask' else -1          # book_side 'ask' = aggressive buy
        price = a1 + SLIP if s > 0 else b1 - SLIP
        oid = self.send_order(OrderRequest(side=Side.BUY if s > 0 else Side.SELL, price=price, quantity=QTY,
                                           order_type=OrderType.IOC))
        self.pending[oid] = s
        self.exit_at = now + HOLD_US
        self.n_entry += 1

    def on_private_order_update(self, event) -> None:
        s = self.pending.get(event.order_id)
        if s is None:
            return
        if event.status in (OrderStatus.FILLED, OrderStatus.PARTIALLY_FILLED):
            self.inv += s * event.filled_quantity
        if event.status in (OrderStatus.FILLED, OrderStatus.CANCELED, OrderStatus.REJECTED):
            self.pending.pop(event.order_id, None)
