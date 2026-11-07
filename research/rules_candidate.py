"""Research-only ablations; the submission remains inventory_market_maker.py."""

from math import ceil, exp, floor
from simulator.models import OrderRequest, OrderStatus, OrderType, Side
from simulator.strategy import BaseStrategy


class RulesCandidate(BaseStrategy):
    LOT_SIZE = 100
    SKEW = 0
    SKEW_START = 0
    EDGE = .5
    IMPROVE = 1
    MAX_POSITION = 100
    MAX_ORDERS = 1
    MIN_TOPUP = 25
    HYSTERESIS = 0
    IMBALANCE = 0
    DEPTH_TICKS = 1
    OFI = 0

    def __init__(self):
        super().__init__()
        self.inventory = 0
        self.orders = {}
        self.previous = None
        self.flow = 0

    def on_order_book_change(self, snapshot, trades):
        bid = next((o.price for o in snapshot.bids if o.owner == 'market'), None)
        ask = next((o.price for o in snapshot.asks if o.owner == 'market'), None)
        if bid is None or ask is None or bid >= ask:
            self.previous = None
            self.flow = 0
            for order_id, order in self.orders.items():
                if not order[3]:
                    self.cancel_order(order_id)
                    order[3] = True
            return
        fair = (bid + ask) / 2
        if self.IMBALANCE or self.OFI:
            bq = sum(o.quantity for o in snapshot.bids if o.owner == 'market' and o.price == bid)
            aq = sum(o.quantity for o in snapshot.asks if o.owner == 'market' and o.price == ask)
            if self.OFI:
                if self.previous is not None:
                    t, b, a, B, A = self.previous
                    change = ((bq if bid >= b else 0) - (B if bid <= b else 0)
                              - (aq if ask <= a else 0) + (A if ask >= a else 0))
                    self.flow = (self.flow * exp(-(snapshot.timestamp_us - t) / 500_000)
                                 + change / max(1, bq + aq))
                self.previous = (snapshot.timestamp_us, bid, ask, bq, aq)
                fair += self.OFI * max(-1, min(1, self.flow))
            if self.IMBALANCE:
                if self.DEPTH_TICKS > 1:
                    bq = sum(o.quantity for o in snapshot.bids if o.owner == 'market'
                             and o.price > bid - self.DEPTH_TICKS)
                    aq = sum(o.quantity for o in snapshot.asks if o.owner == 'market'
                             and o.price < ask + self.DEPTH_TICKS)
                fair += self.IMBALANCE * (ask - bid) / 2 * (bq - aq) / (bq + aq)
        tail = max(0, abs(self.inventory) - self.SKEW_START)
        fair -= self.SKEW * tail * (1 if self.inventory > 0 else -1)
        prices = {Side.BUY: min(bid + self.IMPROVE, floor(fair - self.EDGE), ask - 1),
                  Side.SELL: max(ask - self.IMPROVE, ceil(fair + self.EDGE), bid + 1)}
        for side in (Side.BUY, Side.SELL):
            existing = [(key, order) for key, order in self.orders.items() if order[0] == side]
            sign = 1 if side == Side.BUY else -1
            capacity = self.MAX_POSITION - sign * self.inventory - sum(order[2] for _, order in existing)
            price = prices[side]
            for order_id, order in existing:
                if (abs(order[1] - price) > self.HYSTERESIS or sign * self.inventory >= self.MAX_POSITION) and not order[3]:
                    self.cancel_order(order_id)
                    order[3] = True
            if (len(existing) < self.MAX_ORDERS and capacity > 0 and price > 0
                    and not any(order[3] for _, order in existing)
                    and (not existing or capacity >= self.MIN_TOPUP)):
                quantity = min(self.LOT_SIZE, capacity)
                order_id = self.send_order(OrderRequest(side=side, price=price,
                    quantity=quantity, order_type=OrderType.LIMIT))
                self.orders[order_id] = [side, price, quantity, False]

    def on_private_order_update(self, event):
        order = self.orders.get(event.order_id)
        if order is None:
            return
        if event.status in (OrderStatus.PARTIALLY_FILLED, OrderStatus.FILLED):
            self.inventory += event.filled_quantity * (1 if order[0] == Side.BUY else -1)
            order[2] = event.remaining_quantity
        if event.status in (OrderStatus.FILLED, OrderStatus.CANCELED, OrderStatus.REJECTED):
            self.orders.pop(event.order_id)
