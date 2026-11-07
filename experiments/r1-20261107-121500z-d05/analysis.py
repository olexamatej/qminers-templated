"""Time-weighted book depth diagnostics for the D05 preparation phase."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass


PUBLIC_CUTOFF_TICKS = 20
TOP_LEVEL_COUNT = 5


@dataclass(frozen=True)
class BookOrder:
    """One resting order in a reconstructed book snapshot."""

    price: int
    quantity: int
    is_own: bool = False


@dataclass(frozen=True)
class BookSnapshot:
    """Book state effective at ``time_us``; empty sides are valid states."""

    time_us: int
    bids: Iterable[BookOrder]
    asks: Iterable[BookOrder]
    missing: bool = False


@dataclass(frozen=True)
class PriceLevel:
    total_quantity: int
    own_quantity: int
    external_quantity: int


def aggregate_price_levels(orders: Iterable[BookOrder]) -> dict[int, PriceLevel]:
    """Aggregate individual orders by price while preserving own/external size."""
    totals: dict[int, list[int]] = {}
    for order in orders:
        if not isinstance(order.price, int) or isinstance(order.price, bool):
            raise ValueError("order price must be an integer tick")
        if (
            not isinstance(order.quantity, int)
            or isinstance(order.quantity, bool)
            or order.quantity <= 0
        ):
            raise ValueError("order quantity must be a positive integer")
        if not isinstance(order.is_own, bool):
            raise ValueError("order is_own must be a boolean")
        row = totals.setdefault(order.price, [0, 0, 0])
        row[0] += order.quantity
        if order.is_own:
            row[1] += order.quantity
        else:
            row[2] += order.quantity
    return {
        price: PriceLevel(total, own, external)
        for price, (total, own, external) in totals.items()
    }


def analyze_snapshots(
    snapshots: Iterable[BookSnapshot], start_us: int, end_us: int
) -> dict[str, object]:
    """Summarize a sorted, train-only stream using each state until the next row.

    A snapshot before ``start_us`` supplies the reconstructed prefix state. The
    last in-range state is clipped at ``end_us``. Rows at or after ``end_us`` are
    rejected before their book contents are inspected.
    """
    _require_integer(start_us, "start_us")
    _require_integer(end_us, "end_us")
    if end_us <= start_us:
        raise ValueError("end_us must be greater than start_us")

    window_us = end_us - start_us
    coverage = {
        "window_us": window_us,
        "covered_us": 0,
        "missing_source_us": 0,
        "unobserved_us": 0,
        "empty_bid_us": 0,
        "empty_ask_us": 0,
        "both_sides_empty_us": 0,
        "two_sided_us": 0,
        "locked_or_crossed_us": 0,
    }
    spread_time_ticks_us = 0
    full = _new_book_accumulator()
    public20 = _new_book_accumulator()
    cursor_us = start_us

    def add_interval(snapshot: BookSnapshot, interval_end_us: int) -> None:
        nonlocal cursor_us, spread_time_ticks_us
        snapshot_time_us = _require_integer(snapshot.time_us, "snapshot.time_us")
        left_us = max(snapshot_time_us, start_us)
        right_us = min(interval_end_us, end_us)
        if right_us <= left_us:
            return

        if left_us > cursor_us:
            coverage["unobserved_us"] += left_us - cursor_us
        duration_us = right_us - max(left_us, cursor_us)
        if duration_us <= 0:
            return
        cursor_us = right_us

        if not isinstance(snapshot.missing, bool):
            raise ValueError("snapshot missing flag must be a boolean")
        if snapshot.missing:
            coverage["missing_source_us"] += duration_us
            return

        coverage["covered_us"] += duration_us
        bids = aggregate_price_levels(snapshot.bids)
        asks = aggregate_price_levels(snapshot.asks)
        sorted_bids = sorted(bids, reverse=True)
        sorted_asks = sorted(asks)

        if not bids:
            coverage["empty_bid_us"] += duration_us
        if not asks:
            coverage["empty_ask_us"] += duration_us
        if not bids and not asks:
            coverage["both_sides_empty_us"] += duration_us
        if bids and asks:
            coverage["two_sided_us"] += duration_us
            spread_ticks = sorted_asks[0] - sorted_bids[0]
            spread_time_ticks_us += spread_ticks * duration_us
            if spread_ticks <= 0:
                coverage["locked_or_crossed_us"] += duration_us

        _add_side(full["bid"], bids, sorted_bids, duration_us)
        _add_side(full["ask"], asks, sorted_asks, duration_us)

        public_bids = _within_public_cutoff(bids, sorted_bids, "bid")
        public_asks = _within_public_cutoff(asks, sorted_asks, "ask")
        _add_side(
            public20["bid"],
            public_bids,
            sorted(public_bids, reverse=True),
            duration_us,
        )
        _add_side(
            public20["ask"],
            public_asks,
            sorted(public_asks),
            duration_us,
        )

    previous: BookSnapshot | None = None
    previous_time_us: int | None = None
    for snapshot in snapshots:
        snapshot_time_us = _require_integer(snapshot.time_us, "snapshot.time_us")
        if snapshot_time_us >= end_us:
            raise ValueError("snapshot stream must exclude rows at or after end_us")
        if previous_time_us is not None and snapshot_time_us < previous_time_us:
            raise ValueError("snapshot times must be nondecreasing")
        if previous is not None:
            add_interval(previous, snapshot_time_us)
        previous = snapshot
        previous_time_us = snapshot_time_us

    if previous is not None:
        add_interval(previous, end_us)

    if cursor_us < end_us:
        coverage["unobserved_us"] += end_us - cursor_us

    covered_us = int(coverage["covered_us"])
    two_sided_us = int(coverage["two_sided_us"])
    return {
        "schema_version": 1,
        "window": {"start_us": start_us, "end_us": end_us, "duration_us": window_us},
        "coverage": coverage,
        "mean_spread_ticks": (
            spread_time_ticks_us / two_sided_us if two_sided_us else None
        ),
        "spread_denominator_us": two_sided_us,
        "full": _finish_book_accumulator(full, covered_us),
        "public20": _finish_book_accumulator(public20, covered_us),
    }


def _require_integer(value: object, name: str) -> int:
    if not isinstance(value, int) or isinstance(value, bool):
        raise ValueError(f"{name} must be an integer")
    return value


def _within_public_cutoff(
    levels: dict[int, PriceLevel], sorted_prices: list[int], side: str
) -> dict[int, PriceLevel]:
    if not sorted_prices:
        return {}
    if side == "bid":
        cutoff = sorted_prices[0] - PUBLIC_CUTOFF_TICKS
        return {price: level for price, level in levels.items() if price >= cutoff}
    cutoff = sorted_prices[0] + PUBLIC_CUTOFF_TICKS
    return {price: level for price, level in levels.items() if price <= cutoff}


def _new_side_accumulator() -> dict[str, object]:
    return {
        "time_quantity": {
            "total": 0,
            "own": 0,
            "external": 0,
            "top5_total": 0,
            "top5_own": 0,
            "top5_external": 0,
            "touch_total": 0,
            "touch_own": 0,
            "touch_external": 0,
        },
        "price_time_quantity": {},
    }


def _new_book_accumulator() -> dict[str, dict[str, object]]:
    return {"bid": _new_side_accumulator(), "ask": _new_side_accumulator()}


def _add_side(
    accumulator: dict[str, object],
    levels: dict[int, PriceLevel],
    sorted_prices: list[int],
    duration_us: int,
) -> None:
    sums = accumulator["time_quantity"]
    price_sums = accumulator["price_time_quantity"]
    assert isinstance(sums, dict)
    assert isinstance(price_sums, dict)
    top5_prices = sorted_prices[:TOP_LEVEL_COUNT]
    touch = levels[sorted_prices[0]] if sorted_prices else PriceLevel(0, 0, 0)

    total = sum(level.total_quantity for level in levels.values())
    own = sum(level.own_quantity for level in levels.values())
    external = sum(level.external_quantity for level in levels.values())
    top5_total = sum(levels[price].total_quantity for price in top5_prices)
    top5_own = sum(levels[price].own_quantity for price in top5_prices)
    top5_external = sum(levels[price].external_quantity for price in top5_prices)

    sums["total"] += total * duration_us
    sums["own"] += own * duration_us
    sums["external"] += external * duration_us
    sums["top5_total"] += top5_total * duration_us
    sums["top5_own"] += top5_own * duration_us
    sums["top5_external"] += top5_external * duration_us
    sums["touch_total"] += touch.total_quantity * duration_us
    sums["touch_own"] += touch.own_quantity * duration_us
    sums["touch_external"] += touch.external_quantity * duration_us

    for price, level in levels.items():
        quantity_time = price_sums.setdefault(price, [0, 0, 0])
        quantity_time[0] += level.total_quantity * duration_us
        quantity_time[1] += level.own_quantity * duration_us
        quantity_time[2] += level.external_quantity * duration_us


def _finish_book_accumulator(
    accumulator: dict[str, dict[str, object]], denominator_us: int
) -> dict[str, object]:
    return {
        side: _finish_side_accumulator(side_acc, denominator_us)
        for side, side_acc in accumulator.items()
    }


def _finish_side_accumulator(
    accumulator: dict[str, object], denominator_us: int
) -> dict[str, object]:
    sums = accumulator["time_quantity"]
    price_sums = accumulator["price_time_quantity"]
    assert isinstance(sums, dict)
    assert isinstance(price_sums, dict)
    metrics = {
        "total_depth_lots": "total",
        "own_depth_lots": "own",
        "external_depth_lots": "external",
        "top5_total_depth_lots": "top5_total",
        "top5_own_depth_lots": "top5_own",
        "top5_external_depth_lots": "top5_external",
        "touch_total_lots": "touch_total",
        "touch_own_lots": "touch_own",
        "touch_external_lots": "touch_external",
    }
    result: dict[str, object] = {
        metric: (sums[source] / denominator_us if denominator_us else None)
        for metric, source in metrics.items()
    }
    result["price_level_average_lots"] = {
        str(price): {
            "total_lots": quantities[0] / denominator_us,
            "own_lots": quantities[1] / denominator_us,
            "external_lots": quantities[2] / denominator_us,
        }
        for price, quantities in sorted(price_sums.items())
    } if denominator_us else {}
    return result
