"""Cost-gated taker: cross the spread only when a forecast move beats the round-trip cost.

Ports the my-quant wiki's `aggressive`, `mean-reversion` and `momentum` recipes
(strategy-cookbook). One forecast, in ticks, is chosen by `params.signal`:

- `mean_reversion`: `0.25 * scale * (mean(recent mids) - mid)`, betting a deviation shrinks
- `momentum`:       `3 * scale * mean(recent mid changes)`, betting a move continues
- `microprice`:     `scale * (microprice - mid)`, bounded by half the spread, so at
                    scale 1 it can never pass the gate (a useful null result)

Mids are sampled on a fixed time grid (`sample_s`), so the lookback means the same
thing however busy the tape is. When `|forecast| > spread + buffer` the strategy
sends one IOC at the opposite touch towards the forecast, capped at `max_position`.
Positions are closed by the opposite signal or by the final markout; there is no
separate exit rule, as in the cookbook.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Literal

from simulator.models import (
    BookOrderView,
    OrderBookSnapshot,
    OrderRequest,
    OrderStatus,
    OrderType,
    PrivateOrderEvent,
    Side,
    Trade,
)
from simulator.strategy import BaseStrategy

Signal = Literal['mean_reversion', 'momentum', 'microprice']


@dataclass(frozen=True)
class SignalTakerParams:
    """Tunable knobs; `tools/compare.py --set name=value` overrides them without editing the file."""

    signal: Signal = 'mean_reversion'
    scale: float = 1.0
    # Mid samples kept for the forecast, taken every `sample_s` seconds.
    lookback: int = 20
    sample_s: float = 1.0
    # Extra ticks the forecast must beat on top of the current spread.
    buffer: float = 1.0
    size: int = 5
    max_position: int = 60


class SignalTakerStrategy(BaseStrategy):
    """Take liquidity when the selected forecast exceeds the spread plus a buffer."""

    def __init__(self) -> None:
        super().__init__()
        self.params = SignalTakerParams()
        self._inventory = 0
        # Id and direction (+1 buy, -1 sell) of the IOC awaiting its outcome.
        self._in_flight: tuple[str, int] | None = None
        self._mids: deque[float] = deque()
        self._next_sample_us = 0

    def on_order_book_change(self, snapshot: OrderBookSnapshot, trades: list[Trade]) -> None:
        """Sample the mid, compute the forecast and take if it clears the cost gate."""
        bid = _best_level(snapshot.bids)
        ask = _best_level(snapshot.asks)
        if bid is None or ask is None:
            return
        (best_bid, bid_qty), (best_ask, ask_qty) = bid, ask
        mid = (best_bid + best_ask) / 2

        p = self.params
        if snapshot.timestamp_us >= self._next_sample_us:
            self._mids.append(mid)
            if len(self._mids) > p.lookback + 1:
                self._mids.popleft()
            self._next_sample_us = snapshot.timestamp_us + int(p.sample_s * 1_000_000)

        if self._in_flight is not None or len(self._mids) <= p.lookback // 2:
            return

        forecast = self._forecast(mid, best_bid, bid_qty, best_ask, ask_qty)
        if abs(forecast) <= best_ask - best_bid + p.buffer:
            return

        side = Side.BUY if forecast > 0 else Side.SELL
        sign = 1 if side is Side.BUY else -1
        quantity = min(p.size, p.max_position - sign * self._inventory)
        if quantity <= 0:
            return
        price = best_ask if side is Side.BUY else best_bid
        order_id = self.send_order(OrderRequest(side=side, price=price, quantity=quantity, order_type=OrderType.IOC))
        self._in_flight = (order_id, sign)

    def on_private_order_update(self, event: PrivateOrderEvent) -> None:
        """Track inventory; free the in-flight slot once the IOC is done."""
        if self._in_flight is None or event.order_id != self._in_flight[0]:
            return
        if event.status is OrderStatus.PARTIALLY_FILLED or event.status is OrderStatus.FILLED:
            self._inventory += self._in_flight[1] * event.filled_quantity
        if event.status in (OrderStatus.FILLED, OrderStatus.CANCELED, OrderStatus.REJECTED):
            self._in_flight = None

    def _forecast(self, mid: float, best_bid: int, bid_qty: int, best_ask: int, ask_qty: int) -> float:
        """Predicted mid move in ticks for the configured signal."""
        p = self.params
        mids = self._mids
        match p.signal:
            case 'mean_reversion':
                return 0.25 * p.scale * (sum(mids) / len(mids) - mid)
            case 'momentum':
                return 3 * p.scale * (mids[-1] - mids[0]) / (len(mids) - 1)
            case 'microprice':
                micro = (best_bid * ask_qty + best_ask * bid_qty) / (bid_qty + ask_qty)
                return p.scale * (micro - mid)


def _best_level(orders: list[BookOrderView]) -> tuple[int, int] | None:
    """Price and total market quantity of the best level with any market order (orders are best first)."""
    price: int | None = None
    qty = 0
    for o in orders:
        if o.owner != 'market':
            continue
        if price is None:
            price = o.price
        elif o.price != price:
            break
        qty += o.quantity
    return None if price is None else (price, qty)
