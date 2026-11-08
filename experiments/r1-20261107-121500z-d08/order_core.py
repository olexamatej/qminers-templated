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
