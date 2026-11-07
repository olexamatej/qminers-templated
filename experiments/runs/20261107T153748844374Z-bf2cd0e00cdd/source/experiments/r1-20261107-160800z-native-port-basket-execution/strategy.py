"""Single-venue compatibility adapter for the archived offline basket.

The source coordinator requires one simulator per leg and therefore cannot be
constructed by the official one-book strategy loader.  The original, including
its fitted ridge/one-law model, is preserved separately and is NOT run here.
This adapter deliberately does not infer hedge ratios, model another book, or
synthesize basket fills.  It tests the common passive one-lot execution aspect
on the supplied instrument.  A missing counterpart forecast means no forecast;
there is no multi-instrument profitability claim.
"""

import math

from simulator.models import (
    OrderBookSnapshot,
    OrderRequest,
    OrderStatus,
    OrderType,
    PrivateOrderEvent,
    Side,
    Trade,
)
from simulator.strategy import BaseStrategy


class _Quote:
    def __init__(self, side, price):
        self.side = side
        self.price = price
        self.remaining = 1
        self.retiring = False


class OfflineBasketStrategy(BaseStrategy):
    """Bounded one-book control, not the multi-leg basket experiment itself."""

    def __init__(self):
        super().__init__()
        self.inventory_cap = 12
        self.requote_us = 100_000
        self._position = 0
        self._cash = 0
        self._orders = {}
        self._last_book = None
        self._next_requote_us = None

    def on_order_book_change(self, snapshot: OrderBookSnapshot, trades: list[Trade]):
        bids = [o for o in snapshot.bids if o.owner == "market" and o.quantity > 0]
        asks = [o for o in snapshot.asks if o.owner == "market" and o.quantity > 0]
        if not bids or not asks or bids[0].price >= asks[0].price:
            self._last_book = None
            return
        self._last_book = (max(bids, key=lambda x: x.price).price,
                           min(asks, key=lambda x: x.price).price)
        if self._next_requote_us is None or snapshot.timestamp_us >= self._next_requote_us:
            self._next_requote_us = snapshot.timestamp_us + self.requote_us
            self._requote(snapshot.timestamp_us)

    def _reserved(self, side):
        return sum(q.remaining for q in self._orders.values() if q.side is side)

    def _requote(self, now_us):
        if self._ctx is None or self._last_book is None:
            return
        bid, ask = self._last_book
        # Direct midpoint only: no unobserved asset or future offset enters price.
        fair = (bid + ask) / 2.0
        desired = {}
        if self._position + self._reserved(Side.BUY) < self.inventory_cap:
            desired[Side.BUY] = min(bid, max(1, math.floor(fair - 1)))
        if self._position - self._reserved(Side.SELL) > -self.inventory_cap:
            desired[Side.SELL] = max(ask, math.ceil(fair + 1))
        for oid, quote in list(self._orders.items()):
            if desired.get(quote.side) == quote.price:
                continue
            if not quote.retiring:
                quote.retiring = True
                self.cancel_order(oid)
        for side, price in desired.items():
            if any(q.side is side for q in self._orders.values()):
                continue
            oid = self.send_order(OrderRequest(
                side=side, price=price, quantity=1, order_type=OrderType.LIMIT,
            ))
            self._orders[oid] = _Quote(side, price)

    def on_private_order_update(self, event: PrivateOrderEvent):
        quote = self._orders.get(event.order_id)
        if quote is None or event.filled_quantity <= 0:
            if event.status in (OrderStatus.FILLED, OrderStatus.CANCELED, OrderStatus.REJECTED):
                self._orders.pop(event.order_id, None)
            return
        signed = event.filled_quantity if quote.side is Side.BUY else -event.filled_quantity
        self._position += signed
        self._cash -= signed * event.fill_price
        quote.remaining = event.remaining_quantity
        if event.status in (OrderStatus.FILLED, OrderStatus.CANCELED, OrderStatus.REJECTED):
            self._orders.pop(event.order_id, None)

    def diagnostics(self):
        return {
            "adapter": "single_venue_not_basket",
            "multi_venue_portable": False,
            "position": self._position,
            "cash": self._cash,
            "inventory_cap": self.inventory_cap,
            "live_orders": len(self._orders),
            "has_external_forecast": False,
        }
