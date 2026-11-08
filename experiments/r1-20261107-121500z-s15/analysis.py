"""Past-only touch withdrawal features and paired, blocked prediction checks."""

from __future__ import annotations

from collections import deque
from collections.abc import Iterable, Mapping, Sequence
import math
from numbers import Integral, Real
from typing import Any

import numpy as np


TRAIN_START_US = 8_661
TRAIN_END_US = 7_200_000_000
FLOW_WINDOW_US = 100_000
HORIZONS_US = (100_000, 1_000_000, 5_000_000)


class SchemaError(ValueError):
    """Raised when an input artifact cannot support the registered analysis."""


def _number(value: Any, name: str, *, nonnegative: bool = False) -> float:
    if isinstance(value, bool) or not isinstance(value, Real):
        raise SchemaError(f"{name} must be a finite number")
    result = float(value)
    if not math.isfinite(result) or (nonnegative and result < 0):
        raise SchemaError(f"{name} must be a finite" + (" nonnegative" if nonnegative else "") + " number")
    return result


def _timestamp(value: Any, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, Integral) or value < 0:
        raise SchemaError(f"{name} must be a nonnegative integer timestamp")
    return int(value)


def _require(row: Mapping[str, Any], name: str) -> Any:
    if name not in row:
        raise SchemaError(f"missing required field: {name}")
    return row[name]


def _touch_price(row: Mapping[str, Any], side: str, stage: str) -> Any:
    return _require(row, f"best_{'bid' if side == 'B' else 'ask'}_{stage}_price")


def _event_contribution(row: Mapping[str, Any]) -> tuple[str | None, float, int]:
    """Return (flow field, quantity, event count) for one reconstructed event."""
    operation = _require(row, "operation")
    side = _require(row, "side")
    if side not in ("B", "A"):
        raise SchemaError("side must be 'B' or 'A'")

    if operation == "Cancel":
        price = _require(row, "effective_price")
        quantity = _number(_require(row, "effective_volume"), "effective_volume", nonnegative=True)
        touch_price = _touch_price(row, side, "before")
        if quantity == 0 or price != touch_price:
            return None, 0.0, 0
        return f"cancel_{'bid' if side == 'B' else 'ask'}_touch_qty", quantity, 1

    if operation == "Insert":
        price = _require(row, "price")
        lifespan = _require(row, "lifespan")
        quantity = _number(_require(row, "rested_volume"), "rested_volume", nonnegative=True)
        touch_price = _touch_price(row, side, "after")
        if lifespan not in ("G", "F"):
            raise SchemaError("lifespan must be 'G' or 'F' for Insert rows")
        if lifespan != "G" or quantity == 0 or price != touch_price:
            return None, 0.0, 0
        return f"replenish_{'bid' if side == 'B' else 'ask'}_touch_qty", quantity, 1

    raise SchemaError("operation must be 'Insert' or 'Cancel'")


def aggregate_near_touch_events(
    event_rows: Iterable[Mapping[str, Any]],
    grid_times_us: Sequence[int],
    *,
    window_us: int = FLOW_WINDOW_US,
    feature_start_us: int = TRAIN_START_US,
    train_end_us: int = TRAIN_END_US,
) -> list[dict[str, Any]]:
    """Aggregate one ordered event stream into causal rolling touch-flow rows.

    Cancellations count only volume actually removed at that side's pre-event
    best price. Replenishment counts only G orders that actually rested at that
    side's post-event best price. Event lifetime is never read.
    """
    if window_us <= 0:
        raise ValueError("window_us must be positive")
    if train_end_us > TRAIN_END_US:
        raise ValueError("train_end_us cannot extend beyond the permitted interval")
    if feature_start_us < TRAIN_START_US or feature_start_us >= train_end_us:
        raise ValueError("feature_start_us must lie inside the permitted training interval")

    times = [_timestamp(value, "grid time_us") for value in grid_times_us]
    previous_grid: int | None = None
    for time_us in times:
        if not TRAIN_START_US <= time_us < train_end_us:
            raise SchemaError("grid time is outside the permitted training interval")
        if previous_grid is not None and time_us <= previous_grid:
            raise SchemaError("grid times must be strictly increasing")
        previous_grid = time_us

    pending: deque[tuple[int, str | None, float, int]] = deque()
    iterator = iter(event_rows)
    next_event = next(iterator, None)
    last_event_time: int | None = None
    last_row_index: int | None = None
    results: list[dict[str, Any]] = []

    for time_us in times:
        while next_event is not None:
            event_time = _timestamp(_require(next_event, "event_time_us"), "event_time_us")
            row_index = _timestamp(_require(next_event, "row_index"), "row_index")
            if event_time < TRAIN_START_US:
                raise SchemaError("event rows must be restricted to the permitted training interval")
            if event_time >= train_end_us:
                raise SchemaError("event rows must stop before the permitted training interval ends")
            if last_event_time is not None and event_time < last_event_time:
                raise SchemaError("event timestamps must be nondecreasing in source row order")
            if last_row_index is not None and row_index <= last_row_index:
                raise SchemaError("row_index must increase to preserve original event order")
            if event_time > time_us:
                break

            last_event_time, last_row_index = event_time, row_index
            flow_field, quantity, flow_count = _event_contribution(next_event)
            pending.append((event_time, flow_field, quantity, flow_count))
            next_event = next(iterator, None)

        cutoff = time_us - window_us
        while pending and pending[0][0] <= cutoff:
            pending.popleft()

        row: dict[str, Any] = {
            "time_us": time_us,
            "event_source_time_us": max((item[0] for item in pending), default=None),
            "flow_window_complete": cutoff >= feature_start_us,
            "source_event_count_100ms": len(pending),
            "cancel_bid_touch_qty": 0.0,
            "cancel_ask_touch_qty": 0.0,
            "replenish_bid_touch_qty": 0.0,
            "replenish_ask_touch_qty": 0.0,
            "cancel_bid_touch_events": 0,
            "cancel_ask_touch_events": 0,
            "replenish_bid_touch_events": 0,
            "replenish_ask_touch_events": 0,
        }
        for _, field, quantity, count in pending:
            if field is not None:
                row[field] += quantity
                count_field = field.removesuffix("_qty") + "_events"
                row[count_field] += count
        results.append(row)

    return results


def _flow_signals(flow: Mapping[str, Any]) -> tuple[float, float]:
    cancel_bid = _number(_require(flow, "cancel_bid_touch_qty"), "cancel_bid_touch_qty", nonnegative=True)
    cancel_ask = _number(_require(flow, "cancel_ask_touch_qty"), "cancel_ask_touch_qty", nonnegative=True)
    add_bid = _number(_require(flow, "replenish_bid_touch_qty"), "replenish_bid_touch_qty", nonnegative=True)
    add_ask = _number(_require(flow, "replenish_ask_touch_qty"), "replenish_ask_touch_qty", nonnegative=True)
    return cancel_ask - cancel_bid, add_bid - add_ask


def _sample(
    grid: Mapping[str, Any],
    flow: Mapping[str, Any],
    horizon_us: int,
    train_end_us: int,
) -> tuple[dict[str, Any] | None, str | None]:
    time_us = _timestamp(_require(grid, "time_us"), "time_us")
    if flow.get("time_us") != time_us:
        raise SchemaError("grid and event-flow rows must align one-to-one by time_us")

    source_time = grid.get("source_time_us")
    if source_time is not None and _timestamp(source_time, "source_time_us") > time_us:
        raise SchemaError("market source_time_us is later than its as-of grid time")

    event_source = flow.get("event_source_time_us")
    if event_source is not None:
        event_source = _timestamp(event_source, "event_source_time_us")
        if event_source > time_us:
            raise SchemaError("event source is later than its as-of grid time")

    forward_mid_key = f"forward_mid_{horizon_us // 1_000}ms"
    label_source_key = f"label_source_{horizon_us // 1_000}ms_us"
    forward_mid = grid.get(forward_mid_key)
    label_source = grid.get(label_source_key)
    if label_source is not None:
        label_source = _timestamp(label_source, label_source_key)
        if label_source >= train_end_us:
            raise SchemaError("forward label source must be strictly before train_end_us")
    if not flow.get("flow_window_complete", False):
        return None, "incomplete_flow_window"
    if source_time is None:
        return None, "missing_market_source_time"

    mid = grid.get("mid")
    bid_qty = grid.get("bid_qty")
    ask_qty = grid.get("ask_qty")
    if mid is None:
        return None, "missing_mid"
    if bid_qty is None or ask_qty is None:
        return None, "missing_touch_quantity"
    mid = _number(mid, "mid")
    bid_qty = _number(bid_qty, "bid_qty", nonnegative=True)
    ask_qty = _number(ask_qty, "ask_qty", nonnegative=True)
    total_qty = bid_qty + ask_qty
    if total_qty <= 0:
        return None, "empty_touch"

    if forward_mid is None or label_source is None:
        return None, "missing_forward_label"

    cancel_signal, replenish_signal = _flow_signals(flow)
    return {
        "time_us": int(time_us),
        "label_source_us": int(label_source),
        "label_target_us": int(time_us) + horizon_us,
        "target": _number(forward_mid, forward_mid_key) - mid,
        "touch_imbalance": (bid_qty - ask_qty) / total_qty,
        "cancel_imbalance": cancel_signal,
        "replenishment_imbalance": replenish_signal,
    }, None


def _design(sample: Mapping[str, Any], *, augmented: bool) -> list[float]:
    values = [1.0, float(sample["touch_imbalance"])]
    if augmented:
        values.extend((float(sample["cancel_imbalance"]), float(sample["replenishment_imbalance"])))
    return values


def _mse(actual: Sequence[float], predicted: Sequence[float]) -> float:
    return sum((a - p) ** 2 for a, p in zip(actual, predicted)) / len(actual)


def _fit_predict(
    training: Sequence[Mapping[str, Any]],
    testing: Sequence[Mapping[str, Any]],
    *,
    augmented: bool,
) -> list[float]:
    x_train = np.asarray([_design(row, augmented=augmented) for row in training], dtype=np.float64)
    y_train = np.asarray([row["target"] for row in training], dtype=np.float64)
    x_test = np.asarray([_design(row, augmented=augmented) for row in testing], dtype=np.float64)
    coefficients, _, _, _ = np.linalg.lstsq(x_train, y_train, rcond=None)
    return (x_test @ coefficients).tolist()


def paired_predictive_comparison(
    grid_rows: Sequence[Mapping[str, Any]],
    flow_rows: Sequence[Mapping[str, Any]],
    *,
    horizons_us: Sequence[int] = HORIZONS_US,
    evaluation_blocks: int = 16,
    warmup_fraction: float = 0.20,
    train_start_us: int = TRAIN_START_US,
    train_end_us: int = TRAIN_END_US,
) -> dict[str, Any]:
    """Compare touch-only and touch-plus-flow OLS on identical forward labels.

    The first warmup_fraction of grid rows initializes the first model. Later
    blocks are predicted chronologically with expanding history. A training
    label is admitted only when its source and nominal target are strictly
    before the block start.
    """
    if evaluation_blocks < 1:
        raise ValueError("evaluation_blocks must be positive")
    if not 0 < warmup_fraction < 1:
        raise ValueError("warmup_fraction must be between zero and one")
    if train_start_us != TRAIN_START_US or train_end_us != TRAIN_END_US:
        raise ValueError("the registered training interval is fixed and cannot be changed")
    if len(grid_rows) != len(flow_rows):
        raise SchemaError("grid and event-flow artifacts must have equal row counts")

    times: list[int] = []
    for grid, flow in zip(grid_rows, flow_rows):
        time_us = _timestamp(_require(grid, "time_us"), "time_us")
        if not train_start_us <= time_us < train_end_us:
            raise SchemaError("grid row is outside the permitted training interval")
        if times and time_us <= times[-1]:
            raise SchemaError("grid rows must be strictly increasing")
        if flow.get("time_us") != time_us:
            raise SchemaError("grid and event-flow rows must align one-to-one by time_us")
        times.append(time_us)

    output: dict[str, Any] = {
        "schema_version": 1,
        "comparison": "expanding_ols_touch_vs_touch_plus_cancellation_replenishment",
        "train_start_us": train_start_us,
        "train_end_us": train_end_us,
        "flow_window_us": FLOW_WINDOW_US,
        "warmup_fraction": warmup_fraction,
        "evaluation_blocks": evaluation_blocks,
        "horizons": {},
    }
    warmup_end = max(1, math.ceil(len(grid_rows) * warmup_fraction))
    test_count = max(0, len(grid_rows) - warmup_end)
    actual_blocks = min(evaluation_blocks, test_count)

    for horizon_us in horizons_us:
        if horizon_us not in HORIZONS_US:
            raise ValueError(f"unsupported horizon: {horizon_us}")
        parsed: list[dict[str, Any] | None] = []
        exclusions: dict[str, int] = {}
        for grid, flow in zip(grid_rows, flow_rows):
            row, reason = _sample(grid, flow, horizon_us, train_end_us)
            parsed.append(row)
            if reason is not None:
                exclusions[reason] = exclusions.get(reason, 0) + 1

        block_results: list[dict[str, Any]] = []
        all_targets: list[float] = []
        all_base_predictions: list[float] = []
        all_aug_predictions: list[float] = []

        for block_index in range(actual_blocks):
            start = warmup_end + (block_index * test_count) // actual_blocks
            end = warmup_end + ((block_index + 1) * test_count) // actual_blocks
            block_start_us = times[start]
            training = [
                parsed[index]
                for index in range(start)
                if parsed[index] is not None and parsed[index]["label_source_us"] < block_start_us
                and parsed[index]["label_target_us"] < block_start_us
            ]
            testing = [row for row in parsed[start:end] if row is not None]
            result: dict[str, Any] = {
                "block": block_index + 1,
                "start_us": block_start_us,
                "end_us_exclusive": times[end] if end < len(times) else train_end_us,
                "train_count": len(training),
                "test_count": len(testing),
            }
            if len(training) < 4:
                result["status"] = "insufficient_past_training_rows"
                block_results.append(result)
                continue
            if not testing:
                result["status"] = "no_valid_test_rows"
                block_results.append(result)
                continue

            targets = [float(row["target"]) for row in testing]
            base_predictions = _fit_predict(training, testing, augmented=False)
            augmented_predictions = _fit_predict(training, testing, augmented=True)
            base_mse = _mse(targets, base_predictions)
            augmented_mse = _mse(targets, augmented_predictions)
            result.update(
                {
                    "status": "scored",
                    "baseline_mse": base_mse,
                    "augmented_mse": augmented_mse,
                    "delta_mse": base_mse - augmented_mse,
                }
            )
            block_results.append(result)
            all_targets.extend(targets)
            all_base_predictions.extend(base_predictions)
            all_aug_predictions.extend(augmented_predictions)

        scored_deltas = [row["delta_mse"] for row in block_results if row["status"] == "scored"]
        if scored_deltas:
            block_mean = sum(scored_deltas) / len(scored_deltas)
            if len(scored_deltas) > 1:
                variance = sum((value - block_mean) ** 2 for value in scored_deltas) / (len(scored_deltas) - 1)
                block_se: float | None = math.sqrt(variance / len(scored_deltas))
                interval: list[float] | None = [block_mean - 1.96 * block_se, block_mean + 1.96 * block_se]
            else:
                block_se = None
                interval = None
        else:
            block_mean = block_se = None
            interval = None

        if all_targets:
            baseline_mse = _mse(all_targets, all_base_predictions)
            augmented_mse = _mse(all_targets, all_aug_predictions)
        else:
            baseline_mse = augmented_mse = None
        output["horizons"][str(horizon_us)] = {
            "input_rows": len(grid_rows),
            "out_of_sample_count": len(all_targets),
            "excluded_rows": exclusions,
            "baseline_mse": baseline_mse,
            "augmented_mse": augmented_mse,
            "paired_delta_mse": None if baseline_mse is None else baseline_mse - augmented_mse,
            "block_uncertainty": {
                "scored_blocks": len(scored_deltas),
                "mean_block_delta_mse": block_mean,
                "standard_error": block_se,
                "normal_95_interval": interval,
            },
            "blocks": block_results,
        }
    return output
