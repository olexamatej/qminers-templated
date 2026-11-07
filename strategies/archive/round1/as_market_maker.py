"""Avellaneda–Stoikov market maker with online volatility and a per-side adverse-selection gate.

The my-quant wiki's flagship recipe (arena-strategy-playbook #1 + #2): an analytic
market-making core with cheap alpha tilts and a markout-driven safety gate.

- Reservation price `r = fair - q * gamma * sigma^2 * tau`: the inventory skew grows
  with measured volatility instead of being a fixed ticks-per-lot constant.
- Half-spread `gamma * sigma^2 * tau / 2 + ln(1 + gamma / k) / gamma`: quotes widen
  automatically when the price gets jumpy.
- `fair` is the mid tilted by decayed market taker flow and the microprice.
- Adverse-selection gate: every fill is marked out `markout_horizon_s` later as
  `side * (mid_later - fill_price)`. A side whose recent fills lose on average gets
  that loss added to its half-spread, so it stops being picked off without
  touching the other side.

Units: prices in ticks, time in seconds, sigma^2 in ticks^2 per second. As in
`market_maker.py`, worst-case inventory (position plus every open order on a side)
never exceeds `hard_limit`, so the ±100 penalty is unreachable.
"""

from __future__ import annotations

import math
from collections import deque
from dataclasses import dataclass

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
class ASParams:
    """Tunable knobs; `tools/compare.py --set name=value` overrides them without editing the file."""

    quote_size: int = 5
    # Risk aversion (1/ticks) and fill-intensity decay k (1/ticks) of the AS model.
    gamma: float = 0.02
    k: float = 1.0
    # Horizon the inventory is assumed to be held for, in seconds.
    tau_s: float = 2.0
    # Volatility estimator: mid sampled every `vol_sample_s`, EWMA with this half-life.
    vol_sample_s: float = 0.5
    vol_halflife_s: float = 60.0
    # Prior sigma^2 (ticks^2/s) used until the estimator has data.
    sigma2_prior: float = 1.0
    min_half_spread: float = 1.0
    max_half_spread: float = 10.0
    # Alpha tilts on the fair value (ticks per lot of decayed flow / microprice weight).
    # Off: taker flow does not predict the recorded data (see market_maker.py).
    flow_skew: float = 0.0
    flow_halflife_s: float = 0.6
    imbalance_weight: float = 0.0
    # Adverse-selection gate.
    markout_horizon_s: float = 1.0
    markout_halflife_fills: float = 20.0
    markout_widen: float = 1.0
    max_improve: int = 1
    soft_limit: int = 50
    hard_limit: int = 95
    requote_ticks: int = 1


@dataclass
class _OpenOrder:
    side: Side
    price: int
    remaining: int
    accepted: bool = False
    canceling: bool = False


_SIGN = {Side.BUY: 1, Side.SELL: -1}


class ASMarketMakerStrategy(BaseStrategy):
    """Quote both sides around an inventory- and volatility-aware reservation price."""

    def __init__(self) -> None:
        super().__init__()
        self.params = ASParams()
        self._inventory = 0
        self._orders: dict[str, _OpenOrder] = {}
        self._quote: dict[Side, str | None] = {Side.BUY: None, Side.SELL: None}
        self._flow = 0.0
        self._flow_ts_us: int | None = None
        self._sigma2: float | None = None
        self._vol_anchor: tuple[int, float] | None = None
        # Fills waiting to be marked out: (due time, side sign, fill price).
        self._pending_markouts: deque[tuple[int, int, int]] = deque()
        self._markout: dict[Side, float] = {Side.BUY: 0.0, Side.SELL: 0.0}

    def on_order_book_change(self, snapshot: OrderBookSnapshot, trades: list[Trade]) -> None:
        """Update the estimators, then move each quote towards its AS target."""
        now = snapshot.timestamp_us
        self._update_flow(now, trades)

        bid = _best_level(snapshot.bids)
        ask = _best_level(snapshot.asks)
        if bid is None or ask is None:
            return
        (best_bid, bid_qty), (best_ask, ask_qty) = bid, ask
        mid = (best_bid + best_ask) / 2
        self._update_volatility(now, mid)
        self._settle_markouts(now, mid)

        p = self.params
        micro = (best_bid * ask_qty + best_ask * bid_qty) / (bid_qty + ask_qty)
        fair = mid + p.imbalance_weight * (micro - mid) + p.flow_skew * self._flow
        risk = p.gamma * self.sigma2 * p.tau_s
        reservation = fair - self._inventory * risk
        half = risk / 2 + math.log(1 + p.gamma / p.k) / p.gamma
        half = min(max(half, p.min_half_spread), p.max_half_spread)

        # A side whose fills have been losing on average gets that loss added to its edge.
        bid_half = half + p.markout_widen * max(0.0, -self._markout[Side.BUY])
        ask_half = half + p.markout_widen * max(0.0, -self._markout[Side.SELL])

        bid_price = min(math.floor(reservation - bid_half), best_bid + p.max_improve, best_ask - 1)
        ask_price = max(math.ceil(reservation + ask_half), best_ask - p.max_improve, best_bid + 1)
        self._work_side(Side.BUY, bid_price)
        self._work_side(Side.SELL, ask_price)

    def on_private_order_update(self, event: PrivateOrderEvent) -> None:
        """Track inventory from fills, queue them for markout, and forget finished orders."""
        order = self._orders.get(event.order_id)
        if order is None:
            return

        status = event.status
        if status is OrderStatus.ACCEPTED:
            order.accepted = True
        elif status is OrderStatus.PARTIALLY_FILLED or status is OrderStatus.FILLED:
            sign = _SIGN[order.side]
            self._inventory += sign * event.filled_quantity
            order.remaining = event.remaining_quantity
            if event.fill_price is not None:
                due = event.timestamp_us + int(self.params.markout_horizon_s * 1_000_000)
                self._pending_markouts.append((due, sign, event.fill_price))
            if status is OrderStatus.FILLED:
                self._forget(event.order_id)
        elif status is OrderStatus.CANCELED:
            self._forget(event.order_id)
        elif status is OrderStatus.REJECTED:
            # Either the order itself was refused, or our cancel lost the race to a fill.
            if not order.accepted:
                self._forget(event.order_id)
            else:
                order.canceling = False

    @property
    def sigma2(self) -> float:
        """Current mid variance estimate in ticks^2 per second."""
        return self.params.sigma2_prior if self._sigma2 is None else self._sigma2

    def _update_volatility(self, now_us: int, mid: float) -> None:
        """Every `vol_sample_s`, fold (Δmid)²/Δt into a time-weighted EWMA."""
        if self._vol_anchor is None:
            self._vol_anchor = (now_us, mid)
            return
        t0, m0 = self._vol_anchor
        dt_s = (now_us - t0) / 1_000_000
        if dt_s < self.params.vol_sample_s:
            return
        sample = (mid - m0) ** 2 / dt_s
        if self._sigma2 is None:
            self._sigma2 = sample
        else:
            weight = 1 - 0.5 ** (dt_s / self.params.vol_halflife_s)
            self._sigma2 += weight * (sample - self._sigma2)
        self._vol_anchor = (now_us, mid)

    def _settle_markouts(self, now_us: int, mid: float) -> None:
        """Mark out fills whose horizon has passed and fold them into the per-side EWMA."""
        alpha = 1 - 0.5 ** (1 / self.params.markout_halflife_fills)
        while self._pending_markouts and self._pending_markouts[0][0] <= now_us:
            _, sign, price = self._pending_markouts.popleft()
            side = Side.BUY if sign > 0 else Side.SELL
            self._markout[side] += alpha * (sign * (mid - price) - self._markout[side])

    def _work_side(self, side: Side, target: int) -> None:
        """Keep one quote on `side` at `target`: cancel a stale one, or place a new one if allowed."""
        order_id = self._quote[side]
        if order_id is not None:
            order = self._orders[order_id]
            if not order.canceling and abs(order.price - target) >= self.params.requote_ticks:
                self.cancel_order(order_id)
                order.canceling = True
            return

        size = self._allowed_size(side)
        if size <= 0:
            return
        order_id = self.send_order(OrderRequest(side=side, price=target, quantity=size, order_type=OrderType.LIMIT))
        self._orders[order_id] = _OpenOrder(side=side, price=target, remaining=size)
        self._quote[side] = order_id

    def _allowed_size(self, side: Side) -> int:
        """Largest size that keeps worst-case inventory within the limits if everything fills."""
        p = self.params
        sign = _SIGN[side]
        if sign * self._inventory >= p.soft_limit:
            return 0
        open_qty = sum(o.remaining for o in self._orders.values() if o.side is side)
        return min(p.quote_size, p.hard_limit - sign * self._inventory - open_qty)

    def _forget(self, order_id: str) -> None:
        order = self._orders.pop(order_id)
        if self._quote[order.side] == order_id:
            self._quote[order.side] = None

    def _update_flow(self, now_us: int, trades: list[Trade]) -> None:
        """Exponentially decay the net market taker volume (buys positive) and add the new trades."""
        if self._flow_ts_us is not None and self._flow != 0.0:
            dt_s = (now_us - self._flow_ts_us) / 1_000_000
            self._flow *= 0.5 ** (dt_s / self.params.flow_halflife_s)
        self._flow_ts_us = now_us
        for t in trades:
            if t.taker_owner == 'market':
                self._flow += t.quantity if t.book_side == 'ask' else -t.quantity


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
