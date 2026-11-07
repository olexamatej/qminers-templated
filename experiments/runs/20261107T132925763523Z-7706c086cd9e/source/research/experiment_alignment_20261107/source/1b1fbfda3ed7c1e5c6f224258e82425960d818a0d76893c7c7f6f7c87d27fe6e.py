"""Spread capture with bounded inventory and outstanding exposure.

Parameterized copy of strategies/inventory_market_maker.py (SHA-256 ff12c8d5…, commit d8f7e02):
identical logic; class constants became constructor arguments with the same defaults so
the experiment runner can pass candidate params.
"""

from math import ceil, floor

from simulator.models import OrderRequest, OrderStatus, OrderType, Side
from simulator.strategy import BaseStrategy


class InventoryMarketMaker(BaseStrategy):
    def __init__(self, lot_size=200, max_orders=3, skew=0.0, edge=0.5, improve=1, max_position=100):
        super().__init__()
        self.lot_size = lot_size
        self.max_orders = max_orders
        self.skew = skew
        self.edge = edge
        self.improve = improve
        self.max_position = max_position
        self.inventory = 0
        # order_id -> [side, price, remaining, cancel_sent]
        self.orders = {}

    def on_order_book_change(self, snapshot, trades):
        bid = next((o.price for o in snapshot.bids if o.owner == 'market'), None)
        ask = next((o.price for o in snapshot.asks if o.owner == 'market'), None)
        if bid is None or ask is None or bid >= ask:
            for order_id, order in self.orders.items():
                if not order[3]:
                    self.cancel_order(order_id)
                    order[3] = True
            return
        fair = (bid + ask) / 2 - self.skew * self.inventory
        prices = {Side.BUY: min(bid + self.improve, floor(fair - self.edge), ask - 1),
                  Side.SELL: max(ask - self.improve, ceil(fair + self.edge), bid + 1)}
        for side in (Side.BUY, Side.SELL):
            existing = [(key, order) for key, order in self.orders.items() if order[0] == side]
            sign = 1 if side == Side.BUY else -1
            # Pending submissions and cancellations still reserve their full remaining size.
            capacity = self.max_position - sign * self.inventory - sum(order[2] for _, order in existing)
            price = prices[side]
            for order_id, order in existing:
                if (order[1] != price or sign * self.inventory >= self.max_position) and not order[3]:
                    self.cancel_order(order_id)
                    order[3] = True
            if (len(existing) < self.max_orders and capacity > 0 and price > 0
                    and not any(order[3] for _, order in existing)):
                order_id = self.send_order(OrderRequest(side=side, price=price,
                    quantity=min(self.lot_size, capacity), order_type=OrderType.LIMIT))
                # Keep canceling orders reserved until the exchange confirms termination.
                self.orders[order_id] = [side, price, min(self.lot_size, capacity), False]

    def on_private_order_update(self, event):
        order = self.orders.get(event.order_id)
        if order is None:
            return
        if event.status in (OrderStatus.PARTIALLY_FILLED, OrderStatus.FILLED):
            self.inventory += event.filled_quantity * (1 if order[0] == Side.BUY else -1)
            order[2] = event.remaining_quantity
        if event.status in (OrderStatus.FILLED, OrderStatus.CANCELED, OrderStatus.REJECTED):
            self.orders.pop(event.order_id)
