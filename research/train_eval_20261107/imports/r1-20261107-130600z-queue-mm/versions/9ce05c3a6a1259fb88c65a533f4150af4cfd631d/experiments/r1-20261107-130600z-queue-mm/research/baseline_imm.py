"""Spread capture with bounded inventory and outstanding exposure."""

from math import ceil, floor

from simulator.models import OrderRequest, OrderStatus, OrderType, Side
from simulator.strategy import BaseStrategy


class InventoryMarketMaker(BaseStrategy):
    # Selected using only the first 60% of sample_v2.csv.
    LOT_SIZE = 100
    SKEW = 0
    EDGE = 0.5
    IMPROVE = 1
    MAX_POSITION = 100
    TRADE_START_US = 0  # harness gate added for windowed evaluation

    def __init__(self):
        super().__init__()
        self.inventory = 0
        self.orders = {}

    def on_order_book_change(self, snapshot, trades):
        if snapshot.timestamp_us < self.TRADE_START_US:
            return
        bid = next((o.price for o in snapshot.bids if o.owner == 'market'), None)
        ask = next((o.price for o in snapshot.asks if o.owner == 'market'), None)
        if bid is None or ask is None or bid >= ask:
            for order_id, order in self.orders.items():
                if not order[3]:
                    self.cancel_order(order_id)
                    order[3] = True
            return
        fair = (bid + ask) / 2 - self.SKEW * self.inventory
        prices = {Side.BUY: min(bid + self.IMPROVE, floor(fair - self.EDGE), ask - 1),
                  Side.SELL: max(ask - self.IMPROVE, ceil(fair + self.EDGE), bid + 1)}
        for side in (Side.BUY, Side.SELL):
            existing = [(key, order) for key, order in self.orders.items() if order[0] == side]
            capacity = self.MAX_POSITION - self.inventory if side == Side.BUY else self.MAX_POSITION + self.inventory
            price = prices[side]
            if existing:
                for order_id, order in existing:
                    if (order[1] != price or capacity == 0) and not order[3]:
                        self.cancel_order(order_id)
                        order[3] = True
            elif capacity > 0 and price > 0:
                order_id = self.send_order(OrderRequest(side=side, price=price,
                    quantity=min(self.LOT_SIZE, capacity), order_type=OrderType.LIMIT))
                # Keep canceling orders reserved until the exchange confirms termination.
                self.orders[order_id] = [side, price, min(self.LOT_SIZE, capacity), False]

    def on_private_order_update(self, event):
        order = self.orders.get(event.order_id)
        if order is None:
            return
        if event.status in (OrderStatus.PARTIALLY_FILLED, OrderStatus.FILLED):
            self.inventory += event.filled_quantity * (1 if order[0] == Side.BUY else -1)
            order[2] = event.remaining_quantity
        if event.status in (OrderStatus.FILLED, OrderStatus.CANCELED, OrderStatus.REJECTED):
            self.orders.pop(event.order_id)
