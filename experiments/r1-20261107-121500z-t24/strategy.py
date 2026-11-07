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


class TakerReversalStrategy(BaseStrategy):
    """Fixed past-only deviation probe; all times are integer microseconds."""

    def __init__(
        self,
        deviation_ticks: int = 2,
        history_us: int = 60_000_000,
        sample_us: int = 100_000,
        warmup_us: int = 60_000_000,
        hold_us: int = 1_000_000,
        cooldown_us: int = 1_000_000,
        quantity: int = 1,
        position_limit: int = 20,
        max_spread_ticks: int = 2,
    ) -> None:
        super().__init__()
        if (deviation_ticks <= 0 or sample_us <= 0 or history_us < sample_us
                or warmup_us < history_us or hold_us <= 0 or cooldown_us < 1_000_000
                or not 1 <= quantity <= position_limit <= 20 or max_spread_ticks <= 0):
            raise ValueError('Invalid probe parameters')
        self.deviation_ticks = deviation_ticks
        self.history_us = history_us
        self.sample_us = sample_us
        self.warmup_us = warmup_us
        self.hold_us = hold_us
        self.cooldown_us = cooldown_us
        self.quantity = quantity
        self.max_spread_ticks = max_spread_ticks
        self.core = OrderCore(position_limit=position_limit, max_orders=1)
        self.samples: deque[tuple[int, int | None]] = deque()
        self.mid2_sum = 0
        self.valid_samples = 0
        self.first_public_us: int | None = None
        self.next_sample_us: int | None = None
        self.last_mid2: int | None = None
        self.exit_due_us: int | None = None
        self.next_entry_us = 0

    def _advance_history(self, now: int) -> None:
        lower = now - self.history_us
        while self.samples and self.samples[0][0] < lower:
            _, mid2 = self.samples.popleft()
            if mid2 is not None:
                self.mid2_sum -= mid2
                self.valid_samples -= 1
        # Skip obsolete grid points after a long callback gap. Never backfill
        # them from the current book: last_mid2 belongs to the prior callback.
        self.next_sample_us = max(
            self.next_sample_us,
            ((lower + self.sample_us - 1) // self.sample_us) * self.sample_us,
        )
        while self.next_sample_us < now:
            self.samples.append((self.next_sample_us, self.last_mid2))
            if self.last_mid2 is not None:
                self.mid2_sum += self.last_mid2
                self.valid_samples += 1
            self.next_sample_us += self.sample_us

    def on_order_book_change(self, snapshot: OrderBookSnapshot, trades: list[Trade]) -> None:
        now = self.now_us()
        if self.first_public_us is None:
            self.first_public_us = now
            self.next_sample_us = ((now + self.sample_us - 1) // self.sample_us) * self.sample_us
        self._advance_history(now)
        bid = snapshot.bids[0].price if snapshot.bids else None
        ask = snapshot.asks[0].price if snapshot.asks else None
        self.last_mid2 = bid + ask if bid is not None and ask is not None and bid < ask else None

        if self.core.orders:
            return
        inventory = self.core.inventory
        if inventory:
            if self.exit_due_us is None or now < self.exit_due_us:
                return
            side = Side.SELL if inventory > 0 else Side.BUY
            price = bid if inventory > 0 else ask
            if price is not None:
                self.core.submit(self, OrderRequest(
                    side=side, price=price, quantity=abs(inventory), order_type=OrderType.IOC,
                ))
            return

        if (now < self.next_entry_us or now - self.first_public_us < self.warmup_us
                or self.last_mid2 is None or ask - bid > self.max_spread_ticks
                or not self.valid_samples):
            return
        deviation = self.last_mid2 * self.valid_samples - self.mid2_sum
        threshold = 2 * self.deviation_ticks * self.valid_samples
        if abs(deviation) < threshold:
            return
        side = Side.SELL if deviation > 0 else Side.BUY
        price = bid if side == Side.SELL else ask
        self.core.submit(self, OrderRequest(
            side=side, price=price, quantity=self.quantity, order_type=OrderType.IOC,
        ))

    def on_private_order_update(self, event: PrivateOrderEvent) -> None:
        previous_inventory = self.core.inventory
        self.core.on_private(event)
        if previous_inventory == 0 and self.core.inventory != 0:
            self.exit_due_us = event.timestamp_us + self.hold_us
        if self.core.inventory == 0 and event.order_id not in self.core.orders:
            self.exit_due_us = None
            self.next_entry_us = max(self.next_entry_us, event.timestamp_us + self.cooldown_us)
