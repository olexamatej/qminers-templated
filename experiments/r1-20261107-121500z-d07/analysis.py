"""Event-study aggregation for D07, independent of tape and runner I/O."""

from __future__ import annotations

from bisect import bisect_right
from collections import defaultdict
from math import isfinite, sqrt
from typing import Iterable, Mapping


TRAIN_START_US = 8_661
TRAIN_END_US = 7_200_000_000
BLOCK_US = 60_000_000
HORIZONS_US = {"100ms": 100_000, "1s": 1_000_000, "5s": 5_000_000}

GRID_FIELDS = ("grid_time_us", "source_time_us", "is_missing", "mid")
IMPULSE_FIELDS = ("impulse_id", "event_time_us", "aggressor_side", "executed_quantity")


def aggregate_event_study(
    grid_rows: Iterable[Mapping[str, object]],
    impulses: Iterable[Mapping[str, object]],
    *,
    horizons_us: Mapping[str, int] = HORIZONS_US,
    train_start_us: int = TRAIN_START_US,
    train_end_us: int = TRAIN_END_US,
    block_us: int = BLOCK_US,
    purge_block_boundaries: bool = False,
) -> dict[str, object]:
    """Aggregate signed midpoint markouts, one row per aggressive insert.

    Grid rows use D02's 100 ms as-of values through a small adapter. An impulse
    is already grouped by aggressive insert, with fills from that insert summed
    into ``executed_quantity``. Input order and equal-time impulses are retained.
    """
    _validate_window(train_start_us, train_end_us, block_us, horizons_us)
    grid_times, grid = _prepare_grid(grid_rows)
    prepared_impulses, ignored_out_of_train = _prepare_impulses(
        impulses, train_start_us, train_end_us
    )

    horizon_results: dict[str, object] = {}
    for name, horizon in horizons_us.items():
        horizon_results[name] = _aggregate_horizon(
            grid_times,
            grid,
            prepared_impulses,
            horizon,
            train_end_us,
            block_us,
            purge_block_boundaries,
        )

    return {
        "schema_version": 1,
        "train_window_us": [train_start_us, train_end_us],
        "impulses_in_train": len(prepared_impulses),
        "impulses_outside_train_ignored": ignored_out_of_train,
        "horizons": horizon_results,
    }


def _validate_window(
    start_us: int,
    end_us: int,
    block_us: int,
    horizons_us: Mapping[str, int],
) -> None:
    if not isinstance(start_us, int) or isinstance(start_us, bool):
        raise ValueError("train_start_us must be an integer")
    if not isinstance(end_us, int) or isinstance(end_us, bool) or end_us <= start_us:
        raise ValueError("train_end_us must be an integer greater than train_start_us")
    if not isinstance(block_us, int) or isinstance(block_us, bool) or block_us <= 0:
        raise ValueError("block_us must be a positive integer")
    if not horizons_us:
        raise ValueError("horizons_us must contain at least one horizon")
    for name, horizon in horizons_us.items():
        if not isinstance(name, str) or not name:
            raise ValueError("horizon names must be non-empty strings")
        if not isinstance(horizon, int) or isinstance(horizon, bool) or horizon <= 0:
            raise ValueError(f"horizon {name!r} must be a positive integer")


def _prepare_grid(
    grid_rows: Iterable[Mapping[str, object]],
) -> tuple[list[int], list[dict[str, object]]]:
    times: list[int] = []
    rows: list[dict[str, object]] = []
    previous_source: int | None = None

    for index, raw in enumerate(grid_rows):
        _require_fields(raw, GRID_FIELDS, f"grid row {index}")
        grid_time = _integer(raw["grid_time_us"], f"grid row {index} grid_time_us")
        if times and grid_time <= times[-1]:
            raise ValueError("grid_time_us values must be strictly increasing")

        source_raw = raw["source_time_us"]
        if source_raw is None:
            source_time = None
        else:
            source_time = _integer(source_raw, f"grid row {index} source_time_us")
            if source_time > grid_time:
                raise ValueError("source_time_us cannot be later than grid_time_us")
            if previous_source is not None and source_time < previous_source:
                raise ValueError("source_time_us values must be non-decreasing")
            previous_source = source_time

        missing = raw["is_missing"]
        if not isinstance(missing, bool):
            raise ValueError(f"grid row {index} is_missing must be boolean")
        mid = raw["mid"]
        if not missing and _number_or_none(mid) is None:
            raise ValueError(f"grid row {index} needs a finite mid when is_missing is false")

        times.append(grid_time)
        rows.append(
            {
                "grid_time_us": grid_time,
                "source_time_us": source_time,
                "is_missing": missing,
                "mid": None if missing else float(mid),
            }
        )
    if not rows:
        raise ValueError("grid_rows must not be empty")
    return times, rows


def _prepare_impulses(
    impulses: Iterable[Mapping[str, object]], start_us: int, end_us: int
) -> tuple[list[dict[str, object]], int]:
    prepared: list[dict[str, object]] = []
    seen_ids: set[str] = set()
    outside = 0

    for index, raw in enumerate(impulses):
        _require_fields(raw, IMPULSE_FIELDS, f"impulse {index}")
        impulse_id = raw["impulse_id"]
        if not isinstance(impulse_id, str) or not impulse_id:
            raise ValueError(f"impulse {index} impulse_id must be a non-empty string")
        if impulse_id in seen_ids:
            raise ValueError(f"duplicate impulse_id {impulse_id!r}; aggregate fills per insert")
        seen_ids.add(impulse_id)

        event_time = _integer(raw["event_time_us"], f"impulse {impulse_id} event_time_us")
        side = _aggressor_sign(raw["aggressor_side"], impulse_id)
        quantity = _integer(raw["executed_quantity"], f"impulse {impulse_id} executed_quantity")
        if quantity <= 0:
            raise ValueError(f"impulse {impulse_id} executed_quantity must be positive")
        if event_time < start_us or event_time >= end_us:
            outside += 1
            continue
        prepared.append(
            {
                "impulse_id": impulse_id,
                "event_time_us": event_time,
                "aggressor_sign": side,
                "executed_quantity": quantity,
            }
        )
    return prepared, outside


def _aggregate_horizon(
    grid_times: list[int],
    grid: list[dict[str, object]],
    impulses: list[dict[str, object]],
    horizon_us: int,
    train_end_us: int,
    block_us: int,
    purge_block_boundaries: bool = False,
) -> dict[str, object]:
    exclusions = {
        "boundary_purged": 0,
        "missing_pre_mid": 0,
        "missing_post_mid": 0,
    }
    observations: list[dict[str, object]] = []

    for impulse in impulses:
        event_time = int(impulse["event_time_us"])
        target_time = event_time + horizon_us
        label_end = min(train_end_us, (event_time // block_us + 1) * block_us) if purge_block_boundaries else train_end_us
        if target_time >= label_end:
            exclusions["boundary_purged"] += 1
            continue

        pre = _asof_mid(grid_times, grid, event_time, source_strictly_before=event_time)
        if pre is None:
            exclusions["missing_pre_mid"] += 1
            continue
        post = _asof_mid(grid_times, grid, target_time)
        if post is None or post["source_time_us"] < event_time:
            exclusions["missing_post_mid"] += 1
            continue

        pre_mid = float(pre["mid"])
        post_mid = float(post["mid"])
        raw_change = post_mid - pre_mid
        signed_markout = int(impulse["aggressor_sign"]) * raw_change
        event_block = (event_time // block_us) * block_us
        observations.append(
            {
                "impulse_id": impulse["impulse_id"],
                "event_time_us": event_time,
                "target_time_us": target_time,
                "aggressor_sign": int(impulse["aggressor_sign"]),
                "executed_quantity": int(impulse["executed_quantity"]),
                "pre_source_time_us": pre["source_time_us"],
                "post_source_time_us": post["source_time_us"],
                "pre_source_age_us": event_time - int(pre["source_time_us"]),
                "post_source_age_us": target_time - int(post["source_time_us"]),
                "pre_mid": pre_mid,
                "post_mid": post_mid,
                "mid_change": raw_change,
                "signed_markout": signed_markout,
                "block_start_us": event_block,
            }
        )

    blocks = _summarize_blocks(observations)
    event_means = [float(block["event_weighted_mean"]) for block in blocks]
    quantity_means = [
        float(block["executed_quantity_weighted_mean"])
        for block in blocks
        if block["executed_quantity_weighted_mean"] is not None
    ]
    event_mean = _weighted_mean(observations, weight_key=None)
    quantity_mean = _weighted_mean(observations, weight_key="executed_quantity")

    return {
        "horizon_us": horizon_us,
        "eligible_events": len(observations),
        "excluded_events": exclusions,
        "event_weighted": {
            "mean_signed_markout": event_mean,
            "n_events": len(observations),
            "n_60s_blocks": len(event_means),
            "block_standard_error": _standard_error(event_means),
        },
        "executed_quantity_weighted": {
            "mean_signed_markout": quantity_mean,
            "total_executed_quantity": sum(
                int(row["executed_quantity"]) for row in observations
            ),
            "n_60s_blocks": len(quantity_means),
            "block_standard_error": _standard_error(quantity_means),
        },
        "blocks": blocks,
        "observations": observations,
    }


def _asof_mid(
    grid_times: list[int],
    grid: list[dict[str, object]],
    target_us: int,
    *,
    source_strictly_before: int | None = None,
) -> dict[str, object] | None:
    index = bisect_right(grid_times, target_us) - 1
    while index >= 0:
        row = grid[index]
        source_time = row["source_time_us"]
        if (source_time is not None and source_strictly_before is not None
                and int(source_time) >= source_strictly_before):
            index -= 1
            continue
        if row['is_missing'] or source_time is None:
            return None
        if int(source_time) <= target_us:
            return row
        index -= 1
    return None


def _summarize_blocks(observations: list[dict[str, object]]) -> list[dict[str, object]]:
    grouped: dict[int, list[dict[str, object]]] = defaultdict(list)
    for observation in observations:
        grouped[int(observation["block_start_us"])].append(observation)

    summaries: list[dict[str, object]] = []
    for block_start in sorted(grouped):
        rows = grouped[block_start]
        summaries.append(
            {
                "block_start_us": block_start,
                "n_events": len(rows),
                "executed_quantity": sum(int(row["executed_quantity"]) for row in rows),
                "event_weighted_mean": _weighted_mean(rows, weight_key=None),
                "executed_quantity_weighted_mean": _weighted_mean(
                    rows, weight_key="executed_quantity"
                ),
            }
        )
    return summaries


def _weighted_mean(
    rows: list[dict[str, object]], weight_key: str | None
) -> float | None:
    if not rows:
        return None
    if weight_key is None:
        return sum(float(row["signed_markout"]) for row in rows) / len(rows)
    total_weight = sum(int(row[weight_key]) for row in rows)
    if total_weight == 0:
        return None
    return sum(
        float(row["signed_markout"]) * int(row[weight_key]) for row in rows
    ) / total_weight


def _standard_error(block_means: list[float]) -> float | None:
    if len(block_means) < 2:
        return None
    mean = sum(block_means) / len(block_means)
    sample_variance = sum((value - mean) ** 2 for value in block_means) / (
        len(block_means) - 1
    )
    return sqrt(sample_variance / len(block_means))


def _aggressor_sign(value: object, impulse_id: str) -> int:
    if value in ("buy", "B", 1) and not isinstance(value, bool):
        return 1
    if value in ("sell", "A", -1) and not isinstance(value, bool):
        return -1
    raise ValueError(f"impulse {impulse_id} aggressor_side must be buy/B/1 or sell/A/-1")


def _integer(value: object, field: str) -> int:
    if not isinstance(value, int) or isinstance(value, bool):
        raise ValueError(f"{field} must be an integer")
    return value


def _number_or_none(value: object) -> float | None:
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        return None
    number = float(value)
    return number if isfinite(number) else None


def _require_fields(row: Mapping[str, object], fields: tuple[str, ...], label: str) -> None:
    if not isinstance(row, Mapping):
        raise ValueError(f"{label} must be a mapping")
    missing = [field for field in fields if field not in row]
    if missing:
        raise ValueError(f"{label} missing fields: {', '.join(missing)}")
