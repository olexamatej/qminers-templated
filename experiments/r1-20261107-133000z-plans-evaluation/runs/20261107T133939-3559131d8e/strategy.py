# LOCAL MEASUREMENT SNAPSHOT; activation_us=8661
"""Spread capture with bounded inventory and outstanding exposure."""
from math import ceil, floor
from simulator.models import OrderRequest, OrderStatus, OrderType, Side
from simulator.strategy import BaseStrategy

class InventoryMarketMaker(BaseStrategy):
    LOT_SIZE = 200
    MAX_ORDERS = 3
    SKEW = 0
    EDGE = 0.5
    IMPROVE = 1
    MAX_POSITION = 100

    def __init__(self):
        super().__init__()
        self.inventory = 0
        self.orders = {}

    def _measurement_active_callback(self, snapshot, trades):
        bid = next((o.price for o in snapshot.bids if o.owner == 'market'), None)
        ask = next((o.price for o in snapshot.asks if o.owner == 'market'), None)
        if bid is None or ask is None or bid >= ask:
            for order_id, order in self.orders.items():
                if not order[3]:
                    self.cancel_order(order_id)
                    order[3] = True
            return
        fair = (bid + ask) / 2 - self.SKEW * self.inventory
        prices = {Side.BUY: min(bid + self.IMPROVE, floor(fair - self.EDGE), ask - 1), Side.SELL: max(ask - self.IMPROVE, ceil(fair + self.EDGE), bid + 1)}
        for side in (Side.BUY, Side.SELL):
            existing = [(key, order) for key, order in self.orders.items() if order[0] == side]
            sign = 1 if side == Side.BUY else -1
            capacity = self.MAX_POSITION - sign * self.inventory - sum((order[2] for _, order in existing))
            price = prices[side]
            for order_id, order in existing:
                if (order[1] != price or sign * self.inventory >= self.MAX_POSITION) and (not order[3]):
                    self.cancel_order(order_id)
                    order[3] = True
            if len(existing) < self.MAX_ORDERS and capacity > 0 and (price > 0) and (not any((order[3] for _, order in existing))):
                order_id = self.send_order(OrderRequest(side=side, price=price, quantity=min(self.LOT_SIZE, capacity), order_type=OrderType.LIMIT))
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

    def on_warmup(self, snapshot, trades):
        pass

    def on_order_book_change(self, snapshot, trades):
        if self.now_us() < 8661:
            return self.on_warmup(snapshot, trades)
        return self._measurement_active_callback(snapshot, trades)

    def send_order(self, order):
        if self.now_us() < 8661:
            raise RuntimeError('Order attempted during warmup')
        return super().send_order(order)

    def cancel_order(self, order_id):
        if self.now_us() < 8661:
            raise RuntimeError('Cancel attempted during warmup')
        return super().cancel_order(order_id)

    def modify_order(self, order_id, new_quantity):
        if self.now_us() < 8661:
            raise RuntimeError('Modify attempted during warmup')
        return super().modify_order(order_id, new_quantity)
