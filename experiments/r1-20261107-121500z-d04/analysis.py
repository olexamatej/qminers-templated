"""Preparation-only summaries for causal order lifecycle records.

The adapter from D02's eventual event artifact is deliberately kept outside
this module.  This module accepts one normalized record per source row and the
matches caused by that row, so it can be checked without reading market data.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from typing import Iterable, Literal


Side = Literal["B", "A"]
OrderType = Literal["G", "F"]
Operation = Literal["Insert", "Cancel"]


@dataclass(frozen=True, slots=True)
class MatchRecord:
    """One engine match caused by an Insert event."""

    taker_order_id: str
    maker_order_id: str
    volume: int


@dataclass(frozen=True, slots=True)
class CausalEventRecord:
    """Normalized source row, retaining the original row order.

    Insert records require ``side``, ``volume`` and ``order_type``.  Cancel
    records use ``None`` for those fields; the canceled order's attributes and
    remaining quantity are recovered from the active-order state.
    """

    event_index: int
    timestamp_us: int
    operation: Operation
    order_id: str
    side: Side | None = None
    volume: int | None = None
    order_type: OrderType | None = None
    matches: tuple[MatchRecord, ...] = ()


@dataclass(slots=True)
class _ActiveOrder:
    order_id: str
    side: Side
    order_type: OrderType
    inserted_volume: int
    remaining_volume: int
    inserted_at_us: int
    lifetime_observed: bool


def _new_insert_metrics() -> dict[str, int | Counter[int]]:
    return {
        "count": 0,
        "inserted_volume": 0,
        "matched_volume": 0,
        "size_counts": Counter(),
        "matched_size_counts": Counter(),
    }


def _new_cancel_metrics() -> dict[str, int | Counter[int]]:
    return {"count": 0, "removed_volume": 0, "removed_size_counts": Counter()}


def _new_type_metrics() -> dict[str, object]:
    return {"inserts": _new_insert_metrics(), "cancels": _new_cancel_metrics()}


def _add_lifetime(
    histogram: dict[tuple[Side, OrderType], Counter[tuple[int, str]]],
    order: _ActiveOrder,
    terminal_at_us: int,
    terminal_kind: str,
) -> None:
    if not order.lifetime_observed:
        return
    duration = terminal_at_us - order.inserted_at_us
    if duration < 0:
        raise ValueError("order lifetime cannot be negative")
    histogram[(order.side, order.order_type)][(duration, terminal_kind)] += 1


def _survival_rows(histogram: Counter[tuple[int, str]]) -> list[dict[str, int | float]]:
    """Return a Kaplan-Meier table with fill/cancel as observed termination."""
    remaining = sum(count for _, count in histogram.items())
    survival = 1.0
    rows: list[dict[str, int | float]] = []
    for duration_us in sorted({duration for duration, _ in histogram}):
        observed = histogram[(duration_us, "filled")] + histogram[(duration_us, "canceled")]
        censored = histogram[(duration_us, "right_censored")]
        at_risk = remaining
        if observed:
            survival *= 1.0 - observed / at_risk
        rows.append(
            {
                "duration_us": duration_us,
                "at_risk": at_risk,
                "observed_terminations": observed,
                "right_censored": censored,
                "survival_probability": survival,
            }
        )
        remaining -= observed + censored
    return rows


def _public_metrics(metrics: dict[str, object]) -> dict[str, object]:
    inserts = metrics["inserts"]
    cancels = metrics["cancels"]
    assert isinstance(inserts, dict)
    assert isinstance(cancels, dict)
    sizes = inserts["size_counts"]
    matched_sizes = inserts["matched_size_counts"]
    removed_sizes = cancels["removed_size_counts"]
    assert isinstance(sizes, Counter)
    assert isinstance(matched_sizes, Counter)
    assert isinstance(removed_sizes, Counter)
    return {
        "inserts": {
            "count": inserts["count"],
            "inserted_volume": inserts["inserted_volume"],
            "matched_volume": inserts["matched_volume"],
            "size_counts": [
                {"volume": volume, "count": sizes[volume]} for volume in sorted(sizes)
            ],
            "matched_size_counts": [
                {"volume": volume, "count": matched_sizes[volume]}
                for volume in sorted(matched_sizes)
            ],
        },
        "cancels": {
            "count": cancels["count"],
            "removed_volume": cancels["removed_volume"],
            "removed_size_counts": [
                {"volume": volume, "count": removed_sizes[volume]}
                for volume in sorted(removed_sizes)
            ],
        },
    }


def summarize_causal_events(
    records: Iterable[CausalEventRecord], *, start_us: int, end_us: int
) -> dict[str, object]:
    """Summarize one train interval from its causal event prefix.

    ``records`` must include the market-history prefix needed to reconstruct
    the book and every source row with ``timestamp_us < end_us`` in source row
    order.  The right edge is exclusive.  Any suffix row is rejected to keep
    accidental future use visible.
    """
    if type(start_us) is not int or type(end_us) is not int or start_us < 0 or start_us >= end_us:
        raise ValueError("expected integer bounds with 0 <= start_us < end_us")

    by_side_type = {
        side: {order_type: _new_type_metrics() for order_type in ("G", "F")}
        for side in ("B", "A")
    }
    ioc_by_side = {
        side: {
            "count": 0,
            "inserted_volume": 0,
            "matched_volume": 0,
            "discarded_volume": 0,
            "size_counts": Counter(),
            "matched_size_counts": Counter(),
            "discarded_size_counts": Counter(),
        }
        for side in ("B", "A")
    }
    lifetime_histogram: dict[tuple[Side, OrderType], Counter[tuple[int, str]]] = {
        (side, "G"): Counter() for side in ("B", "A")
    }
    active: dict[str, _ActiveOrder] = {}
    previous_index = -1
    previous_time = -1
    records_in_window = 0
    ignored_cancels = 0

    for event in records:
        if type(event.event_index) is not int or event.event_index <= previous_index:
            raise ValueError("event_index must be a strictly increasing original row index")
        if type(event.timestamp_us) is not int or event.timestamp_us < previous_time:
            raise ValueError("timestamps must be nondecreasing in source row order")
        if event.timestamp_us >= end_us:
            raise ValueError("records must stop before the exclusive interval end")
        if event.timestamp_us < 0:
            raise ValueError("timestamps must be nonnegative")
        previous_index = event.event_index
        previous_time = event.timestamp_us
        if not isinstance(event.order_id, str) or not event.order_id:
            raise ValueError("order_id must be a nonempty string")
        in_window = start_us <= event.timestamp_us < end_us
        if in_window:
            records_in_window += 1

        if event.operation == "Cancel":
            if event.matches or event.side is not None or event.volume is not None or event.order_type is not None:
                raise ValueError("Cancel records must not carry insert fields or matches")
            order = active.pop(event.order_id, None)
            if order is None:
                if in_window:
                    ignored_cancels += 1
                continue
            if in_window:
                cancel_metrics = by_side_type[order.side][order.order_type]["cancels"]
                assert isinstance(cancel_metrics, dict)
                cancel_metrics["count"] += 1
                cancel_metrics["removed_volume"] += order.remaining_volume
                removed_sizes = cancel_metrics["removed_size_counts"]
                assert isinstance(removed_sizes, Counter)
                removed_sizes[order.remaining_volume] += 1
            _add_lifetime(lifetime_histogram, order, event.timestamp_us, "canceled")
            continue

        if event.operation != "Insert":
            raise ValueError(f"unsupported operation: {event.operation!r}")
        if event.side not in ("B", "A") or event.order_type not in ("G", "F"):
            raise ValueError("Insert records require side B/A and order_type G/F")
        if type(event.volume) is not int or event.volume <= 0:
            raise ValueError("Insert records require a positive integer volume")
        if event.order_id in active:
            raise ValueError("an order ID cannot be inserted while it is still active")

        inserted = _ActiveOrder(
            order_id=event.order_id,
            side=event.side,
            order_type=event.order_type,
            inserted_volume=event.volume,
            remaining_volume=event.volume,
            inserted_at_us=event.timestamp_us,
            lifetime_observed=in_window and event.order_type == "G",
        )
        matched_volume = 0
        for match in event.matches:
            if match.taker_order_id != event.order_id:
                raise ValueError("each match must belong to its causative Insert aggressor")
            if type(match.volume) is not int or match.volume <= 0:
                raise ValueError("match volume must be a positive integer")
            if match.maker_order_id == event.order_id:
                raise ValueError("an order cannot match against itself")
            maker = active.get(match.maker_order_id)
            if maker is None:
                raise ValueError("match refers to a maker order that is not active")
            if match.volume > maker.remaining_volume:
                raise ValueError("maker match volume exceeds its active remaining volume")
            maker.remaining_volume -= match.volume
            matched_volume += match.volume
            if maker.remaining_volume == 0:
                del active[maker.order_id]
                _add_lifetime(lifetime_histogram, maker, event.timestamp_us, "filled")

        if matched_volume > event.volume:
            raise ValueError("aggressor matched volume cannot exceed inserted volume")
        if in_window:
            insert_metrics = by_side_type[event.side][event.order_type]["inserts"]
            assert isinstance(insert_metrics, dict)
            size_counts = insert_metrics["size_counts"]
            matched_size_counts = insert_metrics["matched_size_counts"]
            assert isinstance(size_counts, Counter)
            assert isinstance(matched_size_counts, Counter)
            insert_metrics["count"] += 1
            insert_metrics["inserted_volume"] += event.volume
            insert_metrics["matched_volume"] += matched_volume
            size_counts[event.volume] += 1
            matched_size_counts[matched_volume] += 1

        remaining_volume = event.volume - matched_volume
        if event.order_type == "F":
            if in_window:
                ioc = ioc_by_side[event.side]
                ioc["count"] += 1
                ioc["inserted_volume"] += event.volume
                ioc["matched_volume"] += matched_volume
                ioc["discarded_volume"] += remaining_volume
                ioc["size_counts"][event.volume] += 1
                ioc["matched_size_counts"][matched_volume] += 1
                ioc["discarded_size_counts"][remaining_volume] += 1
        elif remaining_volume:
            inserted.remaining_volume = remaining_volume
            active[event.order_id] = inserted
        else:
            _add_lifetime(lifetime_histogram, inserted, event.timestamp_us, "filled")

    for order in active.values():
        _add_lifetime(lifetime_histogram, order, end_us, "right_censored")

    public_by_side_type = {
        side: {
            order_type: _public_metrics(by_side_type[side][order_type])
            for order_type in ("G", "F")
        }
        for side in ("B", "A")
    }
    public_ioc = {
        side: {
            "count": values["count"],
            "inserted_volume": values["inserted_volume"],
            "matched_volume": values["matched_volume"],
            "discarded_volume": values["discarded_volume"],
            "size_counts": [
                {"volume": volume, "count": values["size_counts"][volume]}
                for volume in sorted(values["size_counts"])
            ],
            "matched_size_counts": [
                {"volume": volume, "count": values["matched_size_counts"][volume]}
                for volume in sorted(values["matched_size_counts"])
            ],
            "discarded_size_counts": [
                {"volume": volume, "count": values["discarded_size_counts"][volume]}
                for volume in sorted(values["discarded_size_counts"])
            ],
        }
        for side, values in ioc_by_side.items()
    }
    public_lifetimes = {
        side: {
            "observations": sum(lifetime_histogram[(side, "G")].values()),
            "completed": sum(
                count
                for (_, kind), count in lifetime_histogram[(side, "G")].items()
                if kind in ("filled", "canceled")
            ),
            "right_censored": sum(
                count
                for (_, kind), count in lifetime_histogram[(side, "G")].items()
                if kind == "right_censored"
            ),
            "survival": _survival_rows(lifetime_histogram[(side, "G")]),
        }
        for side in ("B", "A")
    }

    return {
        "interval_us": {"start_inclusive": start_us, "end_exclusive": end_us},
        "records_in_window": records_in_window,
        "ignored_cancel_count": ignored_cancels,
        "by_side_and_order_type": public_by_side_type,
        "ioc": public_ioc,
        "limit_lifetimes": public_lifetimes,
    }
