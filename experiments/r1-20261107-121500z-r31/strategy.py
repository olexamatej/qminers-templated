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


class RandomizedMakerStrategy(BaseStrategy):
    """Draft activity control; probabilities require central TRAIN calibration."""

    def __init__(self, quantity: int = 1, position_limit: int = 20,
                 quote_offset: int = 0, refresh_us: int = 100000,
                 seed: int = 11, buy_probability: float = 0.5,
                 sell_probability: float = 0.5) -> None:
        super().__init__()
        if not 0 < quantity <= position_limit <= 20:
            raise ValueError('Require 0 < quantity <= position_limit <= 20')
        if quote_offset < 0 or refresh_us < 0:
            raise ValueError('Offset and refresh must be nonnegative')
        if not 0 <= seed <= 4294967295 or seed != int(seed):
            raise ValueError('Seed must be a 32-bit unsigned integer')
        if not (0 <= buy_probability <= 1 and 0 <= sell_probability <= 1):
            raise ValueError('Probabilities must be in [0, 1]')
        self.seed = int(seed)
        self.probabilities = {Side.BUY: buy_probability, Side.SELL: sell_probability}
        self.rng_state = {Side.BUY: (self.seed ^ 2654435769) or 1,
                          Side.SELL: (self.seed ^ 608135816) or 1}
        self.side_eligible = {Side.BUY: False, Side.SELL: False}
        self.opportunity_count = {Side.BUY: 0, Side.SELL: 0}
        self.eligible_count = {Side.BUY: 0, Side.SELL: 0}
        self.missing_touch_count = {Side.BUY: 0, Side.SELL: 0}
        self.quantity = quantity
        self.quote_offset = quote_offset
        self.refresh_us = refresh_us
        self.core = OrderCore(position_limit=position_limit, max_orders=2)
        self.next_refresh_us = 0
        self.send_count = 0
        self.cancel_count = 0
        self.refresh_count = 0

    def draw_eligible(self, side: Side) -> bool:
        """One xorshift32 step per side per refresh, independent of order state."""
        state = self.rng_state[side]
        state ^= (state << 13) & 4294967295
        state ^= state >> 17
        state ^= (state << 5) & 4294967295
        self.rng_state[side] = state
        return state / 4294967296 < self.probabilities[side]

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
            self.refresh_count += 1
        for side, views in ((Side.BUY, snapshot.bids), (Side.SELL, snapshot.asks)):
            touch = self.market_touch(views, side)
            price = None if touch is None else (
                touch - self.quote_offset if side == Side.BUY else touch + self.quote_offset)
            if price is not None and price <= 0:
                price = None
            if refresh:
                self.side_eligible[side] = self.draw_eligible(side)
                if price is None:
                    self.missing_touch_count[side] += 1
                else:
                    self.opportunity_count[side] += 1
                    if self.side_eligible[side]:
                        self.eligible_count[side] += 1
            active_id = None
            for order_id, order in self.core.orders.items():
                if order.side == side:
                    active_id = order_id
                    break
            if active_id is not None:
                order = self.core.orders[active_id]
                if price is None or (refresh and (not self.side_eligible[side]
                                                  or order.price != price)):
                    if self.core.cancel(self, active_id):
                        self.cancel_count += 1
                continue
            if refresh and price is not None and self.side_eligible[side]:
                order_id = self.core.submit(self, OrderRequest(
                    side=side, price=price, quantity=self.quantity, order_type=OrderType.LIMIT))
                if order_id is not None:
                    self.send_count += 1

    def on_private_order_update(self, event: PrivateOrderEvent) -> None:
        self.core.on_private(event)
