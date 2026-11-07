"""Short-only taker driven by hybrid-mm's train-fitted one-second v1 forecast.

A strongly negative forecast opens a one-lot short with an IOC at the bid.
After one second, an IOC at the ask covers the residual position. Only the
public callback sends orders; private events update accounting and timing.
"""

from math import tanh

from simulator.models import (
    OrderBookSnapshot,
    OrderRequest,
    OrderStatus,
    OrderType,
    PrivateOrderEvent,
    Side,
    Trade,
)
from simulator.strategy import BaseStrategy


class ManagedOrder:
    def __init__(self, request: OrderRequest) -> None:
        self.side = request.side
        self.remaining = request.quantity
        self.accepted = False


class OrderCore:
    """One-intention accounting with worst-case same-side reservations."""

    def __init__(self, position_limit: int = 1) -> None:
        self.position_limit = position_limit
        self.orders: dict[str, ManagedOrder] = {}
        self.inventory = 0

    def reserved(self, side: Side) -> int:
        return sum(order.remaining for order in self.orders.values() if order.side == side)

    def capacity(self, side: Side) -> int:
        sign = 1 if side == Side.BUY else -1
        return max(0, self.position_limit - sign * self.inventory - self.reserved(side))

    def submit(self, strategy: BaseStrategy, request: OrderRequest) -> str | None:
        if self.orders or request.quantity > self.capacity(request.side):
            return None
        order_id = strategy.send_order(request)
        self.orders[order_id] = ManagedOrder(request)
        return order_id

    def on_private(self, event: PrivateOrderEvent) -> None:
        order = self.orders.get(event.order_id)
        if event.status == OrderStatus.REJECTED:
            # A rejection of a new send ends that intention. There are no
            # cancel/modify actions in this strategy to keep alive on reject.
            if order is not None and not order.accepted and event.message is None:
                del self.orders[event.order_id]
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
            order.remaining = event.remaining_quantity
            if event.status == OrderStatus.FILLED:
                del self.orders[event.order_id]
            return
        if event.status == OrderStatus.CANCELED:
            del self.orders[event.order_id]
            return
        raise ValueError('Unexpected order status for an IOC-only strategy')


class ShortFlowTakerStrategy(BaseStrategy):
    """Open only shorts when the fixed forecast clears its negative threshold."""

    # v1 coefficients from hybrid-mm, fitted on Round 1 train [0, 4740 s).
    COEF = (0.1038, 0.2379, -0.1632, -0.0889, 0.4016, 0.4870,
            -0.0075, -0.1505, -0.0002, -0.0020, 0.0055)
    FLOW_WINDOWS_US = (100_000, 1_000_000, 10_000_000)
    MID_WINDOWS_US = (1_000_000, 10_000_000, 60_000_000)

    def __init__(
        self,
        entry_threshold: float = 1.0,
        hold_us: int = 1_000_000,
        cooldown_us: int = 1_000_000,
        warmup_us: int = 60_000_000,
        max_spread_ticks: int = 1,
    ) -> None:
        super().__init__()
        if (entry_threshold <= 0 or hold_us <= 0 or cooldown_us < 0
                or warmup_us < 60_000_000 or max_spread_ticks != 1):
            raise ValueError('Invalid short-flow parameters')
        self.entry_threshold = entry_threshold
        self.hold_us = hold_us
        self.cooldown_us = cooldown_us
        self.warmup_us = warmup_us
        self.max_spread_ticks = max_spread_ticks
        self.core = OrderCore(position_limit=1)
        self.first_public_us: int | None = None
        self.exit_due_us: int | None = None
        self.next_entry_us = 0
        self.last_prediction = 0.0

        # Public aggressive flow: timestamps and cumulative signed quantity.
        self.flow_times = [-1]
        self.flow_cumulative = [0]
        self.flow_total = 0
        self.flow_pointers = [1, 1, 1]

        # Public mid history, sampled only when the mid changes.
        self.mid_times: list[int] = []
        self.mid_values: list[float] = []
        self.mid_pointers = [0, 0, 0]
        self.last_mid: float | None = None

    def _prediction(self, now: int, bid: int, ask: int, bid_qty: int, ask_qty: int,
                    bid_qty2: int, ask_qty2: int, trades: list[Trade]) -> float:
        signed = 0
        volume = 0
        for trade in trades:
            if trade.taker_owner == 'market':
                volume += trade.quantity
                signed += trade.quantity if trade.book_side == 'ask' else -trade.quantity
        if volume:
            self.flow_total += signed
            self.flow_times.append(now)
            self.flow_cumulative.append(self.flow_total)

        count = len(self.flow_times)
        flow_sums = [0, 0, 0]
        for index, window in enumerate(self.FLOW_WINDOWS_US):
            cutoff = now - window
            pointer = self.flow_pointers[index]
            while pointer < count and self.flow_times[pointer] <= cutoff:
                pointer += 1
            self.flow_pointers[index] = pointer
            flow_sums[index] = self.flow_total - self.flow_cumulative[pointer - 1]

        # Bound retained flow without changing the cumulative-window values.
        if self.flow_pointers[0] > 50_000:
            cut = self.flow_pointers[2] - 1
            del self.flow_times[1:cut]
            del self.flow_cumulative[1:cut]
            self.flow_cumulative[0] = (
                self.flow_cumulative[1] if len(self.flow_cumulative) > 1 else self.flow_total
            )
            for index in range(3):
                self.flow_pointers[index] -= cut - 1

        mid = (bid + ask) * 0.5
        if not self.mid_times or mid != self.last_mid:
            self.mid_times.append(now)
            self.mid_values.append(mid)
            self.last_mid = mid
        count = len(self.mid_times)
        mid_changes = [0.0, 0.0, 0.0]
        for index, window in enumerate(self.MID_WINDOWS_US):
            cutoff = now - window
            pointer = self.mid_pointers[index]
            while pointer + 1 < count and self.mid_times[pointer + 1] <= cutoff:
                pointer += 1
            self.mid_pointers[index] = pointer
            mid_changes[index] = mid - self.mid_values[pointer]
        if self.mid_pointers[0] > 20_000:
            cut = self.mid_pointers[2]
            del self.mid_times[:cut]
            del self.mid_values[:cut]
            for index in range(3):
                self.mid_pointers[index] -= cut

        spread = ask - bid
        imbalance = (bid_qty - ask_qty) / (bid_qty + ask_qty)
        imbalance2 = (bid_qty2 - ask_qty2) / (bid_qty2 + ask_qty2 + 1)
        direction = 1.0 if imbalance > 0 else (-1.0 if imbalance < 0 else 0.0)
        half = direction if spread % 2 == 1 else 0.0
        features = (
            imbalance,
            imbalance * imbalance * imbalance,
            imbalance if spread > 1 else 0.0,
            imbalance2,
            tanh(flow_sums[0] / 300.0),
            tanh(flow_sums[1] / 1000.0),
            tanh(flow_sums[2] / 3000.0),
            mid_changes[0],
            mid_changes[1],
            mid_changes[2],
            half,
        )
        return sum(coefficient * value for coefficient, value in zip(self.COEF, features))

    def on_order_book_change(self, snapshot: OrderBookSnapshot, trades: list[Trade]) -> None:
        now = snapshot.timestamp_us
        if self.first_public_us is None:
            self.first_public_us = now

        bid = ask = 0
        bid_qty = ask_qty = bid_qty2 = ask_qty2 = 0
        for order in snapshot.bids:
            if order.owner != 'market':
                continue
            if bid == 0:
                bid = order.price
            if order.price == bid:
                bid_qty += order.quantity
            elif order.price == bid - 1:
                bid_qty2 += order.quantity
            else:
                break
        for order in snapshot.asks:
            if order.owner != 'market':
                continue
            if ask == 0:
                ask = order.price
            if order.price == ask:
                ask_qty += order.quantity
            elif order.price == ask + 1:
                ask_qty2 += order.quantity
            else:
                break
        if bid == 0 or ask == 0 or ask <= bid:
            return

        self.last_prediction = self._prediction(
            now, bid, ask, bid_qty, ask_qty, bid_qty2, ask_qty2, trades,
        )
        if self.core.orders:
            return

        if self.core.inventory < 0:
            if self.exit_due_us is None or now < self.exit_due_us:
                return
            self.core.submit(self, OrderRequest(
                side=Side.BUY,
                price=ask,
                quantity=-self.core.inventory,
                order_type=OrderType.IOC,
            ))
            return
        if self.core.inventory != 0:
            raise ValueError('Short-only strategy acquired a long position')

        if (now < self.next_entry_us or now - self.first_public_us < self.warmup_us
                or ask - bid > self.max_spread_ticks
                or self.last_prediction >= -self.entry_threshold):
            return
        self.core.submit(self, OrderRequest(
            side=Side.SELL,
            price=bid,
            quantity=1,
            order_type=OrderType.IOC,
        ))

    def on_private_order_update(self, event: PrivateOrderEvent) -> None:
        previous_inventory = self.core.inventory
        self.core.on_private(event)
        if previous_inventory == 0 and self.core.inventory < 0:
            self.exit_due_us = event.timestamp_us + self.hold_us
        if self.core.inventory == 0 and event.order_id not in self.core.orders:
            self.exit_due_us = None
            self.next_entry_us = max(self.next_entry_us, event.timestamp_us + self.cooldown_us)
