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


from collections import deque

from simulator.models import OrderBookSnapshot, OrderType, Trade


class MomentumProbe(BaseStrategy):
    """Fixed mechanistic defaults; no fitted parameters or profitability claim."""

    def __init__(self, quantity: int = 1, position_limit: int = 20,
                 sample_us: int = 100_000, momentum_us: int = 1_000_000,
                 flow_us: int = 5_000_000, threshold_ticks: int = 2,
                 hold_us: int = 1_000_000, cooldown_us: int = 1_000_000) -> None:
        super().__init__()
        if not (1 <= quantity <= position_limit <= 20):
            raise ValueError('Quantity must fit the position cap, at most 20')
        if (sample_us < 100_000 or momentum_us < sample_us or flow_us < momentum_us
                or threshold_ticks < 2 or hold_us < 1_000_000 or cooldown_us < 1_000_000):
            raise ValueError('Parameters must preserve minimum timing and signal bounds')
        self.quantity = quantity
        self.sample_us = sample_us
        self.momentum_us = momentum_us
        self.flow_us = flow_us
        self.threshold_ticks = threshold_ticks
        self.hold_us = hold_us
        self.cooldown_us = cooldown_us
        self.core = OrderCore(position_limit=position_limit, max_orders=1)
        self.samples = deque(maxlen=(flow_us + sample_us - 1) // sample_us + 2)
        self.signed_volume = 0
        self.last_sample_us = None
        self.exit_due_us = None
        self.cooldown_until_us = 0
        self.pending_kind = None

    def on_private_order_update(self, event: PrivateOrderEvent) -> None:
        previous = self.core.inventory
        self.core.on_private(event)
        if previous == 0 and self.core.inventory != 0:
            self.exit_due_us = event.timestamp_us + self.hold_us
        if previous != 0 and self.core.inventory == 0:
            self.exit_due_us = None
            self.cooldown_until_us = event.timestamp_us + self.cooldown_us
        if not self.core.orders:
            if self.pending_kind == 'entry' and self.core.inventory == 0:
                self.cooldown_until_us = event.timestamp_us + self.cooldown_us
            self.pending_kind = None

    def on_order_book_change(self, snapshot: OrderBookSnapshot, trades: list[Trade]) -> None:
        for trade in trades:
            if trade.taker_owner == 'market' and trade.maker_owner == 'market':
                self.signed_volume += trade.quantity if trade.book_side == 'ask' else -trade.quantity
        now = self.now_us()
        if self.last_sample_us is not None and now - self.last_sample_us < self.sample_us:
            return
        self.last_sample_us = now
        bid = next((order.price for order in snapshot.bids if order.owner == 'market'), None)
        ask = next((order.price for order in snapshot.asks if order.owner == 'market'), None)
        mid_twice = None if bid is None or ask is None else bid + ask
        self.samples.append((now, mid_twice, self.signed_volume))
        while len(self.samples) > 1 and self.samples[1][0] <= now - self.flow_us:
            self.samples.popleft()
        if self.core.orders:
            return
        if self.core.inventory:
            if self.exit_due_us is not None and now >= self.exit_due_us:
                side = Side.SELL if self.core.inventory > 0 else Side.BUY
                price = bid if side == Side.SELL else ask
                if price is not None:
                    self._submit(side, price, abs(self.core.inventory), 'exit')
            return
        if mid_twice is None or now < self.cooldown_until_us:
            return
        past_mid = past_volume = None
        for timestamp, mid, volume in self.samples:
            if timestamp <= now - self.momentum_us:
                past_mid = mid
            if timestamp <= now - self.flow_us:
                past_volume = volume
        if past_mid is None or past_volume is None:
            return
        movement = mid_twice - past_mid
        flow = self.signed_volume - past_volume
        if abs(movement) >= 2 * self.threshold_ticks and movement * flow > 0:
            side = Side.BUY if movement > 0 else Side.SELL
            self._submit(side, ask if side == Side.BUY else bid, self.quantity, 'entry')

    def _submit(self, side: Side, price: int, quantity: int, kind: str) -> None:
        order_id = self.core.submit(self, OrderRequest(
            side=side, price=price, quantity=quantity, order_type=OrderType.IOC))
        if order_id is not None:
            self.pending_kind = kind
