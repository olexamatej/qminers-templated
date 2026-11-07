"""Event OFI reference and causal grid adapter; no tape reader or engine changes."""

from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class Touch:
    price: int | None
    quantity: int

    def __post_init__(self):
        if (self.price is None) != (self.quantity == 0) or self.quantity < 0:
            raise ValueError("empty touch is (None, 0); present quantity must be positive")


EMPTY = Touch(None, 0)


@dataclass(frozen=True)
class BBO:
    bid: Touch = EMPTY
    ask: Touch = EMPTY


def aggregate_touch(orders: Iterable[tuple[int, int]], side: str) -> Touch:
    """Aggregate all individual resting orders at the best price."""
    if side not in ("bid", "ask"):
        raise ValueError("side must be bid or ask")
    levels: dict[int, int] = {}
    for price, quantity in orders:
        if quantity <= 0:
            raise ValueError("resting quantities must be positive")
        levels[price] = levels.get(price, 0) + quantity
    if not levels:
        return EMPTY
    best = max(levels) if side == "bid" else min(levels)
    return Touch(best, levels[best])


def _side_change(old: Touch, new: Touch, side: str) -> int:
    if old.price is None:
        return new.quantity
    if new.price is None:
        return -old.quantity
    improvement = new.price > old.price if side == "bid" else new.price < old.price
    if new.price == old.price:
        return new.quantity - old.quantity
    return new.quantity if improvement else -old.quantity


def event_ofi(previous: BBO, current: BBO) -> int:
    """Bid demand change minus ask supply change, in lots, per market row."""
    return (_side_change(previous.bid, current.bid, "bid")
            - _side_change(previous.ask, current.ask, "ask"))


@dataclass(frozen=True)
class GridPoint:
    grid_us: int
    source_us: int | None
    bid: int | None
    ask: int | None
    bid_qty: int
    ask_qty: int
    event_ofi_cumulative: int
    ofi_valid_transitions: int | None = None
    event_count: int | None = None


def causal_grid(events: Iterable[tuple[int, BBO]], grid_us: Iterable[int]) -> list[GridPoint]:
    """Reference adapter: process rows in original order, including every time tie.

    Input must start with the reconstructed prefix from an empty market book.
    Only transitions at or before each grid point enter its cumulative value.
    This adapter has one pending lookahead item; it is not a guarded tape reader.
    Supply already permitted events only, never a raw iterator across train EOF.
    """
    iterator = iter(events)
    pending = next(iterator, None)
    previous, cumulative, source_us = BBO(), 0, None
    result = []
    last_grid = None
    for timestamp in grid_us:
        if last_grid is not None and timestamp <= last_grid:
            raise ValueError("grid must increase strictly")
        while pending is not None and pending[0] <= timestamp:
            event_us, current = pending
            if source_us is not None and event_us < source_us:
                raise ValueError("event timestamps must preserve nondecreasing row order")
            cumulative += event_ofi(previous, current)
            previous, source_us = current, event_us
            pending = next(iterator, None)
        result.append(GridPoint(timestamp, source_us, previous.bid.price,
                                previous.ask.price, previous.bid.quantity,
                                previous.ask.quantity, cumulative))
        last_grid = timestamp
    return result
