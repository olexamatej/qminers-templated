"""Copy this module verbatim into a standalone strategy; append one subclass.

Use submit/cancel for every order and call on_private before policy code.
The frozen engine queues send_order before returning its ID, then delivers
ordered, once-only private events during activation. No callback sends actions.
"""

from simulator.models import OrderRequest, OrderStatus, PrivateOrderEvent, Side
from simulator.strategy import BaseStrategy


class ManagedOrder:
    def __init__(self, request: OrderRequest) -> None:
        self.side = request.side
        self.price = request.price
        self.remaining = request.quantity
        self.accepted = False
        self.cancel_pending = False


class OrderCore:
    def __init__(self, position_limit: int = 20, max_orders: int = 40) -> None:
        if position_limit <= 0 or max_orders <= 0:
            raise ValueError('Limits must be positive')
        self.position_limit = position_limit
        self.max_orders = max_orders
        self.orders: dict[str, ManagedOrder] = {}
        self.inventory = 0
        self.cash = 0
        self.fill_events = 0
        self.filled_volume = 0
        self.send_rejections = 0
        self.action_rejections = 0

    def reserved(self, side: Side) -> int:
        return sum(order.remaining for order in self.orders.values() if order.side == side)

    def capacity(self, side: Side) -> int:
        """Same-side worst case; opposing orders never fund new capacity."""
        sign = 1 if side == Side.BUY else -1
        return max(0, self.position_limit - sign * self.inventory - self.reserved(side))

    def submit(self, strategy: BaseStrategy, request: OrderRequest) -> str | None:
        """Return None without sending when local quantity/order capacity is full."""
        if len(self.orders) >= self.max_orders or request.quantity > self.capacity(request.side):
            return None
        order_id = strategy.send_order(request)
        self.orders[order_id] = ManagedOrder(request)
        return order_id

    def cancel(self, strategy: BaseStrategy, order_id: str) -> bool:
        """Cancel once, including before acceptance; reserve until confirmation."""
        order = self.orders.get(order_id)
        if order is None or order.cancel_pending:
            return False
        strategy.cancel_order(order_id)
        order.cancel_pending = True
        return True

    def on_private(self, event: PrivateOrderEvent) -> None:
        order = self.orders.get(event.order_id)
        if event.status == OrderStatus.REJECTED:
            # New-send rejection has no prior acceptance. A cancel/modify
            # rejection is not evidence that an accepted order stopped living.
            if order is not None and not order.accepted and event.message is None:
                self.send_rejections += 1
                del self.orders[event.order_id]
            else:
                self.action_rejections += 1
                if order is not None:
                    order.cancel_pending = False
            return
        if order is None:
            raise ValueError('Private event for an untracked order')

        if event.status == OrderStatus.ACCEPTED:
            order.accepted = True
            return

        if event.status in (OrderStatus.PARTIALLY_FILLED, OrderStatus.FILLED):
            if (event.fill_price is None or event.filled_quantity <= 0
                    or order.remaining - event.filled_quantity != event.remaining_quantity):
                raise ValueError('Expected an ordered per-match fill increment')
            sign = 1 if order.side == Side.BUY else -1
            self.inventory += sign * event.filled_quantity
            self.cash -= sign * event.filled_quantity * event.fill_price
            self.fill_events += 1
            self.filled_volume += event.filled_quantity
            order.remaining = event.remaining_quantity
            if event.status == OrderStatus.FILLED:
                del self.orders[event.order_id]
            return

        if event.status == OrderStatus.CANCELED:
            del self.orders[event.order_id]
            return

        if event.status == OrderStatus.MODIFIED:
            order.remaining = event.remaining_quantity


from simulator.models import OrderBookSnapshot, OrderType, Trade


class TouchImbalanceMakerStrategy(BaseStrategy):
    """T18 touch maker gated by market-only imbalance at fixed threshold zero."""

    def __init__(self, quantity: int = 1, position_limit: int = 20,
                 quote_offset: int = 0, refresh_us: int = 100000) -> None:
        super().__init__()
        if not 0 < quantity <= position_limit <= 20:
            raise ValueError('Require 0 < quantity <= position_limit <= 20')
        if quote_offset < 0 or refresh_us < 0:
            raise ValueError('Offset and refresh must be nonnegative')
        self.quantity = quantity
        self.quote_offset = quote_offset
        self.refresh_us = refresh_us
        self.core = OrderCore(position_limit=position_limit, max_orders=2)
        self.next_refresh_us = 0
        self.send_count = 0
        self.cancel_count = 0
        self.refresh_count = 0
        self.counter_limit = 9223372036854775807
        self.last_imbalance: float | None = None
        # Fixed-size, saturating decision/request counts, never confirmed quote-time.
        self.eligibility_counts = {
            'callbacks': 0, 'missing_touch': 0,
            'positive': 0, 'negative': 0, 'ties': 0,
            'buy_eligible_callbacks': 0, 'sell_eligible_callbacks': 0,
            'buy_eligible_refreshes': 0, 'sell_eligible_refreshes': 0,
            'buy_send_requests': 0, 'sell_send_requests': 0,
            'buy_cancel_requests': 0, 'sell_cancel_requests': 0,
            'buy_capacity_blocked': 0, 'sell_capacity_blocked': 0,
        }

    def count(self, key: str) -> None:
        self.eligibility_counts[key] = min(
            self.counter_limit, self.eligibility_counts[key] + 1)

    def market_touch(self, views, side: Side) -> int | None:
        levels: dict[int, int] = {}
        for order in views:
            if order.owner == 'market':
                levels[order.price] = levels.get(order.price, 0) + order.quantity
        prices = [price for price, quantity in levels.items() if quantity > 0]
        if not prices:
            return None
        return max(prices) if side == Side.BUY else min(prices)

    def on_order_book_change(self, snapshot: OrderBookSnapshot, trades: list[Trade]) -> None:
        now = self.now_us()
        refresh = now >= self.next_refresh_us
        if refresh:
            self.next_refresh_us = now + self.refresh_us
            self.refresh_count = min(self.counter_limit, self.refresh_count + 1)
        bid = self.market_touch(snapshot.bids, Side.BUY)
        ask = self.market_touch(snapshot.asks, Side.SELL)
        bid_qty = sum(order.quantity for order in snapshot.bids
                      if order.owner == 'market' and order.price == bid)
        ask_qty = sum(order.quantity for order in snapshot.asks
                      if order.owner == 'market' and order.price == ask)
        self.count('callbacks')
        if bid is None or ask is None or bid_qty <= 0 or ask_qty <= 0:
            self.last_imbalance = None
            self.count('missing_touch')
        else:
            self.last_imbalance = (bid_qty - ask_qty) / (bid_qty + ask_qty)
            self.count('positive' if bid_qty > ask_qty else (
                'negative' if bid_qty < ask_qty else 'ties'))
        imbalance = self.last_imbalance
        for side, touch, allowed, name in (
                (Side.BUY, bid, imbalance is not None and imbalance >= 0, 'buy'),
                (Side.SELL, ask, imbalance is not None and imbalance <= 0, 'sell')):
            if allowed:
                self.count(name + '_eligible_callbacks')
                if refresh:
                    self.count(name + '_eligible_refreshes')
            price = None if touch is None or not allowed else (
                touch - self.quote_offset if side == Side.BUY else touch + self.quote_offset)
            if price is not None and price <= 0:
                price = None
            active_id = None
            for order_id, order in self.core.orders.items():
                if order.side == side:
                    active_id = order_id
                    break
            if active_id is not None:
                order = self.core.orders[active_id]
                if price is None or (refresh and order.price != price):
                    if self.core.cancel(self, active_id):
                        self.cancel_count = min(self.counter_limit, self.cancel_count + 1)
                        self.count(name + '_cancel_requests')
                continue
            if refresh and price is not None:
                order_id = self.core.submit(self, OrderRequest(
                    side=side, price=price, quantity=self.quantity, order_type=OrderType.LIMIT))
                if order_id is not None:
                    self.send_count = min(self.counter_limit, self.send_count + 1)
                    self.count(name + '_send_requests')
                else:
                    self.count(name + '_capacity_blocked')

    def on_private_order_update(self, event: PrivateOrderEvent) -> None:
        self.core.on_private(event)
