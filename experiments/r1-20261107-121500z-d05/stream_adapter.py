"""Streaming D02 scalar adapters for the D05 TRAIN book diagnostic."""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import os
import platform
import sys
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, Iterator


TRAIN_START_US = 8_661
TRAIN_END_US = 7_200_000_000
DATASET_SHA256 = "362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940"


@dataclass(frozen=True)
class ScalarBookState:
    """One exact post-market-event aggregate book state."""

    time_us: int
    bid: int | None
    ask: int | None
    bid_touch_qty: int
    ask_touch_qty: int
    bid_full_qty: int
    ask_full_qty: int
    bid_public_qty: int
    ask_public_qty: int


@dataclass(frozen=True)
class GridDepthState:
    """One 100 ms as-of sample with cumulative public occupied-level depths."""

    time_us: int
    source_time_us: int | None
    bid: int | None
    ask: int | None
    bid_cumulative_depths: tuple[int, int, int, int, int]
    ask_cumulative_depths: tuple[int, int, int, int, int]


def _parse_int(value: str | None, field: str, *, blank_ok: bool = False) -> int | None:
    if value is None or value == "":
        if blank_ok:
            return None
        raise ValueError(f"{field} is required")
    try:
        parsed = int(value)
    except (TypeError, ValueError) as error:
        raise ValueError(f"{field} must be an integer, got {value!r}") from error
    return parsed


def _side_state(row: dict[str, str], side: str) -> tuple[int | None, int, int, int]:
    price = _parse_int(row.get(side), side, blank_ok=True)
    touch = _parse_int(row.get(f"{side}_qty"), f"{side}_qty")
    full = _parse_int(row.get(f"{side}_total_qty"), f"{side}_total_qty")
    public = _parse_int(row.get(f"{side}_public_qty"), f"{side}_public_qty")
    assert touch is not None and full is not None and public is not None
    if min(touch, full, public) < 0:
        raise ValueError(f"{side} quantities must be nonnegative")
    if public > full or touch > full:
        raise ValueError(f"{side} aggregate quantities exceed full depth")
    if price is None and (touch != 0 or full != 0 or public != 0):
        raise ValueError(f"empty {side} must have zero quantities")
    if price is not None and (touch == 0 or full == 0 or public < touch):
        raise ValueError(f"occupied {side} must have positive, consistent quantities")
    return price, touch, full, public


def iter_event_states(
    path: str | Path, *, start_us: int, end_us: int
) -> Iterator[ScalarBookState]:
    """Read only the D02 event artifact, preserving source row order."""
    previous_time: int | None = None
    previous_sequence: int | None = None
    with gzip.open(path, "rt", newline="") as stream:
        reader = csv.DictReader(stream)
        required = {
            "sequence", "timestamp_us", "bid", "ask", "bid_qty", "ask_qty",
            "bid_total_qty", "ask_total_qty", "bid_public_qty", "ask_public_qty",
        }
        if reader.fieldnames is None or not required.issubset(reader.fieldnames):
            raise ValueError("D02 events artifact is missing required scalar columns")
        for row in reader:
            timestamp = _parse_int(row.get("timestamp_us"), "timestamp_us")
            sequence = _parse_int(row.get("sequence"), "sequence")
            assert timestamp is not None and sequence is not None
            if timestamp >= end_us:
                raise ValueError("event stream must exclude rows at or after end_us")
            if timestamp < start_us and previous_time is None:
                # Prefix states may be supplied to establish the train-start book.
                pass
            if previous_time is not None and timestamp < previous_time:
                raise ValueError("event timestamps must be nondecreasing")
            if previous_sequence is not None and sequence <= previous_sequence:
                raise ValueError("event sequence must be strictly increasing")
            bid, bid_touch, bid_full, bid_public = _side_state(row, "bid")
            ask, ask_touch, ask_full, ask_public = _side_state(row, "ask")
            yield ScalarBookState(
                time_us=timestamp,
                bid=bid,
                ask=ask,
                bid_touch_qty=bid_touch,
                ask_touch_qty=ask_touch,
                bid_full_qty=bid_full,
                ask_full_qty=ask_full,
                bid_public_qty=bid_public,
                ask_public_qty=ask_public,
            )
            previous_time = timestamp
            previous_sequence = sequence


def _parse_depth_row(
    row: dict[str, str], side: str, side_missing: bool
) -> tuple[int, int, int, int, int]:
    values = []
    previous = 0
    for level in range(1, 6):
        field = f"{side}_depth_{level}"
        value = _parse_int(row.get(field), field, blank_ok=side_missing)
        quantity = 0 if value is None else value
        if quantity < previous or quantity < 0:
            raise ValueError(f"{side} cumulative public depths must be nonnegative and nondecreasing")
        values.append(quantity)
        previous = quantity
    return tuple(values)  # type: ignore[return-value]


def iter_grid_states(path: str | Path, *, end_us: int) -> Iterator[GridDepthState]:
    """Read the D02 100 ms as-of grid and reject future or malformed samples."""
    previous_time: int | None = None
    with open(path, "rt", newline="") as stream:
        reader = csv.DictReader(stream)
        required = {
            "timestamp_us", "source_timestamp_us", "bid", "ask",
            "bid_depth_1", "bid_depth_2", "bid_depth_3", "bid_depth_4", "bid_depth_5",
            "ask_depth_1", "ask_depth_2", "ask_depth_3", "ask_depth_4", "ask_depth_5",
            "bid_missing", "ask_missing",
        }
        if reader.fieldnames is None or not required.issubset(reader.fieldnames):
            raise ValueError("D02 grid artifact is missing required sample columns")
        for row in reader:
            timestamp = _parse_int(row.get("timestamp_us"), "timestamp_us")
            source_time = _parse_int(row.get("source_timestamp_us"), "source_timestamp_us")
            assert timestamp is not None and source_time is not None
            if timestamp >= end_us:
                raise ValueError("grid stream must exclude rows at or after end_us")
            if previous_time is not None and timestamp < previous_time:
                raise ValueError("grid timestamps must be nondecreasing")
            if source_time > timestamp:
                raise ValueError("grid source timestamp is in the future")
            bid_missing = _parse_int(row.get("bid_missing"), "bid_missing")
            ask_missing = _parse_int(row.get("ask_missing"), "ask_missing")
            assert bid_missing is not None and ask_missing is not None
            if bid_missing not in (0, 1) or ask_missing not in (0, 1):
                raise ValueError("grid missing flags must be 0 or 1")
            bid = _parse_int(row.get("bid"), "bid", blank_ok=bool(bid_missing))
            ask = _parse_int(row.get("ask"), "ask", blank_ok=bool(ask_missing))
            if bool(bid_missing) != (bid is None) or bool(ask_missing) != (ask is None):
                raise ValueError("grid side prices disagree with missing flags")
            yield GridDepthState(
                time_us=timestamp,
                source_time_us=None if source_time < 0 else source_time,
                bid=bid,
                ask=ask,
                bid_cumulative_depths=_parse_depth_row(row, "bid", bool(bid_missing)),
                ask_cumulative_depths=_parse_depth_row(row, "ask", bool(ask_missing)),
            )
            previous_time = timestamp


def _weighted_intervals(
    states: Iterable[ScalarBookState | GridDepthState], start_us: int, end_us: int
) -> Iterator[tuple[ScalarBookState | GridDepthState | None, int]]:
    if end_us <= start_us:
        raise ValueError("end_us must be greater than start_us")
    cursor = start_us
    previous: ScalarBookState | GridDepthState | None = None
    previous_time: int | None = None
    for state in states:
        timestamp = state.time_us
        if timestamp >= end_us:
            raise ValueError("state stream must exclude rows at or after end_us")
        if previous_time is not None and timestamp < previous_time:
            raise ValueError("state timestamps must be nondecreasing")
        if previous is None:
            if timestamp > cursor:
                yield None, min(timestamp, end_us) - cursor
                cursor = min(timestamp, end_us)
        else:
            left = max(previous_time if previous_time is not None else start_us, start_us)
            right = min(timestamp, end_us)
            if left > cursor:
                yield None, left - cursor
                cursor = left
            interval_start = max(left, cursor)
            if right > interval_start:
                yield previous, right - interval_start
                cursor = right
        previous = state
        previous_time = timestamp
    if previous is not None:
        left = max(previous_time if previous_time is not None else start_us, start_us)
        if left > cursor:
            yield None, left - cursor
            cursor = left
        interval_start = max(left, cursor)
        if end_us > interval_start:
            yield previous, end_us - interval_start
            cursor = end_us
    if cursor < end_us:
        yield None, end_us - cursor


def analyze_event_states(
    states: Iterable[ScalarBookState], start_us: int, end_us: int
) -> dict[str, object]:
    """Time-integrate event states without creating per-event book snapshots."""
    coverage = {
        "window_us": end_us - start_us,
        "covered_us": 0,
        "unobserved_us": 0,
        "empty_bid_us": 0,
        "empty_ask_us": 0,
        "both_sides_empty_us": 0,
        "two_sided_us": 0,
        "locked_or_crossed_us": 0,
    }
    side_integrals = {
        side: {name: 0 for name in ("full_total", "public_total", "touch")}
        for side in ("bid", "ask")
    }
    spread_integral = 0
    spread_denominator = 0
    event_rows = 0
    same_timestamp_updates = 0
    previous_timestamp: int | None = None

    def count_rows() -> Iterator[ScalarBookState]:
        nonlocal event_rows, same_timestamp_updates, previous_timestamp
        for item in states:
            event_rows += 1
            if previous_timestamp == item.time_us:
                same_timestamp_updates += 1
            previous_timestamp = item.time_us
            yield item

    for state, duration in _weighted_intervals(count_rows(), start_us, end_us):
        if state is None:
            coverage["unobserved_us"] += duration
            continue
        if not isinstance(state, ScalarBookState):
            raise TypeError("event analyzer requires ScalarBookState values")
        coverage["covered_us"] += duration
        if state.bid is None:
            coverage["empty_bid_us"] += duration
        if state.ask is None:
            coverage["empty_ask_us"] += duration
        if state.bid is None and state.ask is None:
            coverage["both_sides_empty_us"] += duration
        if state.bid is not None and state.ask is not None:
            coverage["two_sided_us"] += duration
            spread = state.ask - state.bid
            spread_integral += spread * duration
            spread_denominator += duration
            if spread <= 0:
                coverage["locked_or_crossed_us"] += duration
        side_integrals["bid"]["full_total"] += state.bid_full_qty * duration
        side_integrals["bid"]["public_total"] += state.bid_public_qty * duration
        side_integrals["bid"]["touch"] += state.bid_touch_qty * duration
        side_integrals["ask"]["full_total"] += state.ask_full_qty * duration
        side_integrals["ask"]["public_total"] += state.ask_public_qty * duration
        side_integrals["ask"]["touch"] += state.ask_touch_qty * duration

    covered_us = int(coverage["covered_us"])

    def finish_view(total_name: str) -> dict[str, object]:
        return {
            side: {
                "total_depth_lots": (
                    side_integrals[side][total_name] / covered_us if covered_us else None
                ),
                "touch_queue_lots": (
                    side_integrals[side]["touch"] / covered_us if covered_us else None
                ),
            }
            for side in ("bid", "ask")
        }

    full_view = finish_view("full_total")
    public_view = finish_view("public_total")
    depth_comparison = {
        side: {
            "full_minus_public_mean_lots": (
                full_view[side]["total_depth_lots"] - public_view[side]["total_depth_lots"]
                if covered_us else None
            ),
            "public_share_of_full": (
                public_view[side]["total_depth_lots"] / full_view[side]["total_depth_lots"]
                if full_view[side]["total_depth_lots"] else None
            ),
        }
        for side in ("bid", "ask")
    }

    return {
        "measurement_basis": "Exact post-event D02 scalar state, held until the next source timestamp; equal-time rows preserve input order and only the last state has positive duration.",
        "event_rows": event_rows,
        "same_timestamp_updates": same_timestamp_updates,
        "coverage": coverage,
        "initial_state_before_first_train_event": {
            "status": "unknown",
            "duration_within_interval_us": coverage["unobserved_us"],
        },
        "mean_spread_ticks": (
            spread_integral / spread_denominator if spread_denominator else None
        ),
        "spread_denominator_us": spread_denominator,
        "full": full_view,
        "public20": public_view,
        "full_vs_public20": depth_comparison,
        "price_level_profiles_available": False,
        "ownership_context": {
            "source": "D02 is a market-only reconstruction with no user actions or user orders.",
            "own_resting_quantity_in_input_lots": 0,
            "all_input_quantity_is_market_book_quantity": True,
        },
    }


def analyze_grid_states(
    states: Iterable[GridDepthState], start_us: int, end_us: int
) -> dict[str, object]:
    """Time-integrate 100 ms as-of cumulative depth samples, separately."""
    coverage = {
        "window_us": end_us - start_us,
        "covered_us": 0,
        "missing_source_us": 0,
        "unobserved_us": 0,
        "empty_bid_us": 0,
        "empty_ask_us": 0,
        "both_sides_empty_us": 0,
        "two_sided_us": 0,
        "locked_or_crossed_us": 0,
    }
    depth_integrals = {side: [0] * 5 for side in ("bid", "ask")}
    sample_rows = 0
    source_rows = 0
    grid_rows = 0
    same_timestamp_updates = 0
    previous_timestamp: int | None = None

    def count_rows() -> Iterator[GridDepthState]:
        nonlocal grid_rows, same_timestamp_updates, previous_timestamp
        for item in states:
            grid_rows += 1
            if previous_timestamp == item.time_us:
                same_timestamp_updates += 1
            previous_timestamp = item.time_us
            yield item

    for state, duration in _weighted_intervals(count_rows(), start_us, end_us):
        if state is None:
            coverage["unobserved_us"] += duration
            continue
        if not isinstance(state, GridDepthState):
            raise TypeError("grid analyzer requires GridDepthState values")
        sample_rows += 1
        if state.source_time_us is None:
            coverage["missing_source_us"] += duration
            continue
        source_rows += 1
        coverage["covered_us"] += duration
        if state.bid is None:
            coverage["empty_bid_us"] += duration
        if state.ask is None:
            coverage["empty_ask_us"] += duration
        if state.bid is None and state.ask is None:
            coverage["both_sides_empty_us"] += duration
        if state.bid is not None and state.ask is not None:
            coverage["two_sided_us"] += duration
            spread = state.ask - state.bid
            if spread <= 0:
                coverage["locked_or_crossed_us"] += duration
        for index, value in enumerate(state.bid_cumulative_depths):
            depth_integrals["bid"][index] += value * duration
        for index, value in enumerate(state.ask_cumulative_depths):
            depth_integrals["ask"][index] += value * duration

    covered_us = int(coverage["covered_us"])
    return {
        "measurement_basis": "D02 100 ms epoch-aligned as-of grid; each sampled value is held to the next grid timestamp and the last is clipped at train end. This is sampled depth, not exact-event depth.",
        "grid_rows": grid_rows,
        "same_timestamp_updates": same_timestamp_updates,
        "sample_rows_with_positive_duration": sample_rows,
        "rows_with_source_state_and_positive_duration": source_rows,
        "coverage": coverage,
        "initial_state_before_first_grid_sample": {
            "status": "unknown",
            "duration_within_interval_us": coverage["unobserved_us"],
        },
        "first5_public_occupied_level_quantities": {
            "values_are_cumulative": True,
            "meaning": "bid_depth_k and ask_depth_k sum lots across the first k occupied public price levels; when fewer than k levels exist, the value saturates.",
            "average_lots_by_cumulative_level": {
                side: {
                    f"level_{index + 1}_cumulative": (
                        depth_integrals[side][index] / covered_us if covered_us else None
                    )
                    for index in range(5)
                }
                for side in ("bid", "ask")
            },
        },
    }


def sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _file_metadata(path: str | Path, expected_sha256: str) -> dict[str, object]:
    actual = sha256_file(path)
    if actual != expected_sha256:
        raise ValueError(f"input hash mismatch for {path}: expected {expected_sha256}, got {actual}")
    return {
        "path": str(Path(path).resolve()),
        "bytes": Path(path).stat().st_size,
        "sha256": actual,
    }


def run_measurement(args: argparse.Namespace) -> dict[str, object]:
    if args.dataset != DATASET_SHA256:
        raise ValueError("unexpected dataset manifest")
    if (args.start_us, args.end_us) != (TRAIN_START_US, TRAIN_END_US):
        raise ValueError("only the locked D02 TRAIN interval is permitted")
    event_meta = _file_metadata(args.events, args.events_sha256)
    grid_meta = _file_metadata(args.grid, args.grid_sha256)
    started_at = datetime.now(timezone.utc).isoformat()
    started = time.perf_counter()
    event_metrics = analyze_event_states(
        iter_event_states(args.events, start_us=args.start_us, end_us=args.end_us),
        args.start_us,
        args.end_us,
    )
    grid_metrics = analyze_grid_states(
        iter_grid_states(args.grid, end_us=args.end_us), args.start_us, args.end_us
    )
    elapsed = time.perf_counter() - started
    if args.expected_event_rows is not None and event_metrics["event_rows"] != args.expected_event_rows:
        raise ValueError(
            f"event row count mismatch: expected {args.expected_event_rows}, got {event_metrics['event_rows']}"
        )
    if args.expected_grid_rows is not None and grid_metrics["grid_rows"] != args.expected_grid_rows:
        raise ValueError(
            f"grid row count mismatch: expected {args.expected_grid_rows}, got {grid_metrics['grid_rows']}"
        )
    return {
        "schema_version": 1,
        "dataset": args.dataset,
        "interval_us": [args.start_us, args.end_us],
        "inputs": {
            "events": {**event_meta, "rows_read": event_metrics["event_rows"]},
            "grid_100ms": {**grid_meta, "rows_read": grid_metrics["grid_rows"]},
        },
        "event_time_metrics": event_metrics,
        "sampled_grid_metrics": grid_metrics,
        "provenance": {
            "command": [sys.executable, *sys.argv],
            "code_commit": args.code_commit,
            "source_sha256": {
                str(Path(__file__).resolve()): sha256_file(__file__),
                str(Path(__file__).with_name("analysis.py").resolve()): sha256_file(
                    Path(__file__).with_name("analysis.py")
                ),
            },
            "interval_us": [args.start_us, args.end_us],
            "dataset_manifest_sha256": args.dataset,
            "environment": {
                "python": sys.version,
                "executable": sys.executable,
                "platform": platform.platform(),
                "OMP_NUM_THREADS": os.environ.get("OMP_NUM_THREADS"),
                "OPENBLAS_NUM_THREADS": os.environ.get("OPENBLAS_NUM_THREADS"),
                "MKL_NUM_THREADS": os.environ.get("MKL_NUM_THREADS"),
            },
            "started_at_utc": started_at,
            "analysis_elapsed_seconds": elapsed,
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--events", required=True)
    parser.add_argument("--grid", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--events-sha256", required=True)
    parser.add_argument("--grid-sha256", required=True)
    parser.add_argument("--code-commit", required=True)
    parser.add_argument("--start-us", type=int, default=TRAIN_START_US)
    parser.add_argument("--end-us", type=int, default=TRAIN_END_US)
    parser.add_argument("--expected-event-rows", type=int)
    parser.add_argument("--expected-grid-rows", type=int)
    args = parser.parse_args()
    result = run_measurement(args)
    Path(args.output).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({
        "output": str(Path(args.output).resolve()),
        "interval_us": result["interval_us"],
        "analysis_elapsed_seconds": result["provenance"]["analysis_elapsed_seconds"],
        "event_time_coverage_us": result["event_time_metrics"]["coverage"]["covered_us"],
        "sampled_grid_coverage_us": result["sampled_grid_metrics"]["coverage"]["covered_us"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
