"""Passive market maker: rest one quote per side around a skewed fair value and earn the spread.

The opposite of `trend_follower.py`: instead of taking liquidity with IOC orders
it provides it with LIMIT orders, and is paid the spread whenever the tape trades
into it. Three adjustments shift the fair value the quotes sit around:

- inventory: holding +N lots pulls both quotes down, so selling gets more likely
  than buying (and vice versa), which keeps the position mean-reverting to zero
- order flow: a time-decayed sum of market taker volume; aggressive buying moves
  the quotes up. It paid on the old synthetic sample (trades started trends) but
  loses on the recorded data, where flow predicts nothing, so it is off by default
- book imbalance: the microprice, leaning towards the side with less resting size

Book imbalance is the one signal that predicts the next move on the recorded data
(corr ~0.45 at 0.5 s), but shifting quotes with it pushes them off a 1-2 tick
touch. `pull_imbalance` uses it defensively instead: when the touch is lopsided,
the quote on the side about to be run over is withdrawn.

Risk is bounded by construction: an order is only sent when the inventory plus
*every* open order on that side stays within `hard_limit`, so even if all of it
fills at once the position never crosses the ±100 penalty wall.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace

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


@dataclass(frozen=True)
class MarketMakerParams:
    """Tunable knobs; `tools/compare.py --set name=value` overrides them without editing the file.

    Defaults come from experiment r1-20261107-123500z-mm-capacity: tuned on the Round 1 train
    split, confirmed on validation (80.6k vs 52.8k for the previous defaults, no penalty).
    They use the whole inventory budget: |inventory| often sits at `hard_limit`, which by
    construction stays below the ±100 penalty. Previous defaults: quote_size 60,
    inventory_skew 0.05, levels 1, soft_limit 50.
    """

    quote_size: int = 95
    # Minimum distance in ticks between the fair value and each quote.
    edge: float = 0.25
    # Never improve the market's own touch by more than this many ticks (0: join it).
    max_improve: int = 0
    # Ticks of fair-value shift per lot held (sign opposes the inventory).
    inventory_skew: float = 0.01
    # Ticks of fair-value shift per lot of decayed net taker flow.
    flow_skew: float = 0.0
    flow_halflife_s: float = 0.6
    # 0 quotes around the mid, 1 around the size-weighted microprice.
    imbalance_weight: float = 0.0
    # Withdraw the ask when touch imbalance (bid-ask)/(bid+ask) exceeds this, the bid when below
    # its negative. Imbalance lies in [-1, 1], so the default never pulls.
    pull_imbalance: float = 1.0
    # Same test, but shrink the threatened resting quote to `shrink_to` lots with a modify, which
    # keeps its queue position (a cancel loses it). The default never shrinks.
    shrink_imbalance: float = 1.0
    shrink_to: int = 1
    # Cancel a shrunk quote (to be replaced at full size) once the imbalance no longer threatens it.
    regrow: bool = False
    # Stop quoting the side that would grow |inventory| beyond this.
    soft_limit: int = 80
    # Inventory plus all open orders on a side never exceeds this.
    hard_limit: int = 95
    # Leave a resting quote alone unless its target moved by at least this many ticks.
    requote_ticks: int = 1
    # Price levels quoted per side, each `quote_size` (inner levels get headroom first),
    # `level_step` ticks apart.
    levels: int = 2
    level_step: int = 1
    # When |inventory| exceeds `flatten_above`, send an IOC at the opposite touch back to `flatten_to`.
    flatten_above: int = 1000
    flatten_to: int = 0


@dataclass
class _OpenOrder:
    side: Side
    price: int
    remaining: int
    # Quote level it occupies, None for a flattening IOC.
    level: int | None
    accepted: bool = False
    canceling: bool = False
    shrinking: bool = False
    shrunk: bool = False


_SIGN = {Side.BUY: 1, Side.SELL: -1}


class MarketMakerStrategy(BaseStrategy):
    """Quote both sides around a skewed fair value, one working order per side and level."""

    def __init__(self, **overrides: int | float | bool) -> None:
        """No arguments in submission; keyword overrides of `MarketMakerParams` for `experiment.py` candidates."""
        super().__init__()
        self.params = replace(MarketMakerParams(), **overrides)
        self._inventory = 0
        self._orders: dict[str, _OpenOrder] = {}
        self._quote: dict[tuple[Side, int], str] = {}
        self._flatten_id: str | None = None
        self._flow = 0.0
        self._flow_ts_us: int | None = None

    def on_order_book_change(self, snapshot: OrderBookSnapshot, trades: list[Trade]) -> None:
        """Update the flow signal, then move each quote towards its target price."""
        self._update_flow(snapshot.timestamp_us, trades)

        touch = _market_touch(snapshot)
        if touch is None:
            return
        best_bid, bid_qty, best_ask, ask_qty = touch

        p = self.params
        mid = (best_bid + best_ask) / 2
        micro = (best_bid * ask_qty + best_ask * bid_qty) / (bid_qty + ask_qty)
        fair = (
            mid
            + p.imbalance_weight * (micro - mid)
            + p.flow_skew * self._flow
            - p.inventory_skew * self._inventory
        )

        bid_price = min(math.floor(fair - p.edge), best_bid + p.max_improve, best_ask - 1)
        ask_price = max(math.ceil(fair + p.edge), best_ask - p.max_improve, best_bid + 1)

        imbalance = (bid_qty - ask_qty) / (bid_qty + ask_qty)
        pull_bid = imbalance < -p.pull_imbalance
        pull_ask = imbalance > p.pull_imbalance
        shrink_bid = imbalance < -p.shrink_imbalance
        shrink_ask = imbalance > p.shrink_imbalance
        for level in range(p.levels):
            offset = level * p.level_step
            self._work_quote(Side.BUY, level, None if pull_bid else bid_price - offset, shrink_bid)
            self._work_quote(Side.SELL, level, None if pull_ask else ask_price + offset, shrink_ask)

        if abs(self._inventory) > p.flatten_above and self._flatten_id is None:
            side = Side.SELL if self._inventory > 0 else Side.BUY
            price = best_bid if side is Side.SELL else best_ask
            self._flatten_id = self._send(side, price, abs(self._inventory) - p.flatten_to, None)

    def on_private_order_update(self, event: PrivateOrderEvent) -> None:
        """Track inventory from fills and forget orders once they are done."""
        order = self._orders.get(event.order_id)
        if order is None:
            return

        status = event.status
        if status is OrderStatus.ACCEPTED:
            order.accepted = True
        elif status is OrderStatus.PARTIALLY_FILLED or status is OrderStatus.FILLED:
            self._inventory += _SIGN[order.side] * event.filled_quantity
            order.remaining = event.remaining_quantity
            if status is OrderStatus.FILLED:
                self._forget(event.order_id)
        elif status is OrderStatus.MODIFIED:
            order.remaining = event.remaining_quantity
            order.shrinking = False
            order.shrunk = True
        elif status is OrderStatus.CANCELED:
            self._forget(event.order_id)
        elif status is OrderStatus.REJECTED:
            # The order itself was refused, or our cancel/modify lost the race to a fill.
            if not order.accepted:
                self._forget(event.order_id)
            else:
                order.canceling = False
                order.shrinking = False

    def _work_quote(self, side: Side, level: int, target: int | None, shrink: bool = False) -> None:
        """Keep one quote per side and level at `target` (None: none): cancel a stale one, shrink a
        threatened one, or place a new one if allowed."""
        p = self.params
        order_id = self._quote.get((side, level))
        if order_id is not None:
            order = self._orders[order_id]
            if order.canceling:
                return
            regrow = p.regrow and order.shrunk and not shrink
            if target is None or abs(order.price - target) >= p.requote_ticks or regrow:
                self.cancel_order(order_id)
                order.canceling = True
            elif shrink and order.accepted and not order.shrinking and order.remaining > p.shrink_to:
                self.modify_order(order_id, p.shrink_to)
                order.shrinking = True
            return

        if target is None:
            return
        size = self._allowed_size(side)
        if size <= 0:
            return
        self._quote[(side, level)] = self._send(side, target, size, level)

    def _allowed_size(self, side: Side) -> int:
        """Largest size that keeps worst-case inventory within the limits if everything fills."""
        p = self.params
        sign = _SIGN[side]
        if sign * self._inventory >= p.soft_limit:
            return 0
        open_qty = sum(o.remaining for o in self._orders.values() if o.side is side)
        headroom = p.hard_limit - sign * self._inventory - open_qty
        return min(p.quote_size, headroom)

    def _send(self, side: Side, price: int, quantity: int, level: int | None) -> str:
        """A LIMIT quote for `level`, or an IOC (flattening) when `level` is None."""
        order_type = OrderType.IOC if level is None else OrderType.LIMIT
        order_id = self.send_order(OrderRequest(side=side, price=price, quantity=quantity, order_type=order_type))
        self._orders[order_id] = _OpenOrder(side=side, price=price, remaining=quantity, level=level)
        return order_id

    def _forget(self, order_id: str) -> None:
        order = self._orders.pop(order_id)
        if order.level is None:
            self._flatten_id = None
        elif self._quote.get((order.side, order.level)) == order_id:
            del self._quote[(order.side, order.level)]

    def _update_flow(self, now_us: int, trades: list[Trade]) -> None:
        """Exponentially decay the net market taker volume (buys positive) and add the new trades."""
        if self._flow_ts_us is not None and self._flow != 0.0:
            dt_s = (now_us - self._flow_ts_us) / 1_000_000
            self._flow *= 0.5 ** (dt_s / self.params.flow_halflife_s)
        self._flow_ts_us = now_us
        for t in trades:
            if t.taker_owner == 'market':
                self._flow += t.quantity if t.book_side == 'ask' else -t.quantity


def _market_touch(snapshot: OrderBookSnapshot) -> tuple[int, int, int, int] | None:
    """Best bid, its size, best ask, its size, counting only other participants' orders."""
    bid = _best_level(snapshot.bids)
    ask = _best_level(snapshot.asks)
    if bid is None or ask is None:
        return None
    return bid[0], bid[1], ask[0], ask[1]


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
