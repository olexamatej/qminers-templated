"""Synthetic reference callbacks for native accelerator equivalence tests."""

from collections import deque
from math import exp

import numpy as np

from simulator.models import OrderBookSnapshot, OrderRequest, OrderStatus, OrderType, PrivateOrderEvent, Side, Trade
from simulator.strategy import BaseStrategy

POWERS = np.zeros((1, 5), dtype=np.int64)
COEFFICIENTS = np.zeros(1)
THRESHOLD = 1.5


class NativeReferenceStrategy(BaseStrategy):
    def __init__(self) -> None:
        super().__init__()
        self._history = [deque(), deque(), deque()]
        self._flow_time = None
        self._flow_side = 0
        self._inventory = 0
        self._orders = {}

    def _features(self, snapshot: OrderBookSnapshot, trades: list[Trade]):
        flow = sum((1 if trade.book_side == 'ask' else -1) * trade.quantity
                   for trade in trades if trade.taker_owner == 'market')
        if flow:
            self._flow_time = snapshot.timestamp_us
            self._flow_side = 1 if flow > 0 else -1
        bid = next((order for order in snapshot.bids if order.owner == 'market'), None)
        ask = next((order for order in snapshot.asks if order.owner == 'market'), None)
        if bid is None or ask is None:
            return None
        mid = (bid.price + ask.price) / 2
        features = []
        for history, lag, scale in zip(self._history, (500_000, 2_000_000, 8_000_000), (5, 10, 15)):
            history.append((snapshot.timestamp_us, mid))
            while len(history) > 1 and history[1][0] <= snapshot.timestamp_us - lag:
                history.popleft()
            features.append(max(-3, min(3, (mid - history[0][1]) / scale)))
        elapsed = 0 if self._flow_time is None else (snapshot.timestamp_us - self._flow_time) / 1_000_000
        features.extend(self._flow_side * exp(-elapsed / decay) for decay in (1, 5))
        return features

    def on_order_book_change(self, snapshot: OrderBookSnapshot, trades: list[Trade]) -> None:
        features = self._features(snapshot, trades)
        if features is None or self._orders:
            return
        prediction = float(np.prod(np.power(features, POWERS), axis=1) @ COEFFICIENTS)
        if prediction > THRESHOLD:
            target, side, quotes = 100, Side.BUY, snapshot.asks
        elif prediction < -THRESHOLD:
            target, side, quotes = -100, Side.SELL, snapshot.bids
        else:
            return
        quantity = abs(target - self._inventory)
        if not quantity:
            return
        best = next((quote for quote in quotes if quote.owner == 'market'), None)
        if best is None:
            return
        order_id = self.send_order(OrderRequest(
            side=side, price=best.price, quantity=min(quantity, best.quantity), order_type=OrderType.IOC,
        ))
        self._orders[order_id] = side

    def on_private_order_update(self, event: PrivateOrderEvent) -> None:
        side = self._orders.get(event.order_id)
        if side is None:
            return
        if event.status in (OrderStatus.PARTIALLY_FILLED, OrderStatus.FILLED):
            self._inventory += event.filled_quantity * (1 if side == Side.BUY else -1)
        if event.status in (OrderStatus.FILLED, OrderStatus.CANCELED, OrderStatus.REJECTED):
            self._orders.pop(event.order_id)
