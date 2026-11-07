"""Causal S12 trade-flow preparation for the locked Round 1 train interval."""

from collections.abc import Mapping, Sequence

import numpy as np


TRAIN_START_US = 8_661
TRAIN_END_US = 7_200_000_000
FLOW_WINDOW_US = 5_000_000
HORIZONS_US = (("100ms", 100_000), ("1s", 1_000_000), ("5s", 5_000_000))

_GRID_FIELDS = (
    "timestamp_us",
    "mid",
    "mid_source_us",
    "mid_missing",
    "market_market_signed_trade_volume_cumulative",
    "market_market_trade_source_us",
    "market_market_trade_missing",
)


def _integer_vector(name: str, values: object) -> np.ndarray:
    raw = np.asarray(values)
    if raw.ndim != 1:
        raise ValueError(f"{name} must be one-dimensional")
    if np.issubdtype(raw.dtype, np.integer):
        return raw.astype(np.int64, copy=False)
    if not np.issubdtype(raw.dtype, np.floating):
        raise ValueError(f"{name} must contain integers")
    if not np.all(np.isfinite(raw)) or not np.all(raw == np.floor(raw)):
        raise ValueError(f"{name} must contain finite integers")
    limits = np.iinfo(np.int64)
    if np.any(raw < limits.min) or np.any(raw > limits.max):
        raise ValueError(f"{name} values exceed int64")
    return raw.astype(np.int64)


def _bool_vector(name: str, values: object) -> np.ndarray:
    raw = np.asarray(values)
    if raw.ndim != 1 or not np.all(np.isin(raw, (False, True, 0, 1))):
        raise ValueError(f"{name} must be a one-dimensional boolean vector")
    return raw.astype(np.bool_, copy=False)


def _same_length(name: str, values: np.ndarray, expected: int) -> None:
    if len(values) != expected:
        raise ValueError(f"{name} length {len(values)} does not match {expected}")


def _validate_asof_source(
    name: str,
    source_us: np.ndarray,
    timestamp_us: np.ndarray,
    missing: np.ndarray,
) -> None:
    present_source = source_us[~missing]
    if np.any(present_source < 0):
        raise ValueError(f"{name} must be nonnegative when present")
    if np.any(present_source > timestamp_us[~missing]):
        raise ValueError(f"{name} contains a source later than its as-of timestamp")
    if np.any(np.diff(present_source) < 0):
        raise ValueError(f"{name} must be nondecreasing")


def _validate_blocks(
    blocks: Sequence[tuple[str, int, int]],
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    if not blocks:
        raise ValueError("at least one train block is required")

    names: list[str] = []
    starts: list[int] = []
    ends: list[int] = []
    cursor = TRAIN_START_US
    for block in blocks:
        if len(block) != 3:
            raise ValueError("each block must be (name, start_us, end_us)")
        name, start, end = block
        if not isinstance(name, str) or not name:
            raise ValueError("block names must be nonempty strings")
        if name in names:
            raise ValueError(f"duplicate block name: {name}")
        start_us, end_us = int(start), int(end)
        if start_us != cursor or end_us <= start_us or end_us > TRAIN_END_US:
            raise ValueError("blocks must partition the locked train interval in order")
        names.append(name)
        starts.append(start_us)
        ends.append(end_us)
        cursor = end_us
    if cursor != TRAIN_END_US:
        raise ValueError("blocks must end at the locked train boundary")
    return (
        np.asarray(names),
        np.asarray(starts, dtype=np.int64),
        np.asarray(ends, dtype=np.int64),
    )


def prepare_s12_grid(
    grid: Mapping[str, object],
    blocks: Sequence[tuple[str, int, int]],
) -> dict[str, np.ndarray]:
    """Prepare one causal 5 s flow feature and three within-block future labels.

    ``grid`` is the S12 adapter schema documented in ``analysis-schema.md``.
    It contains only the locked train interval; source timestamps may be older
    than the train start when they describe a valid as-of value reconstructed
    from the prefix. ``blocks`` must partition train and is supplied by the
    coordinator when the campaign's analysis blocks are frozen.
    """
    absent = [field for field in _GRID_FIELDS if field not in grid]
    if absent:
        raise ValueError(f"grid is missing required fields: {', '.join(absent)}")

    timestamp_us = _integer_vector("timestamp_us", grid["timestamp_us"])
    count = len(timestamp_us)
    if count == 0:
        raise ValueError("grid must contain train rows")
    if np.any(np.diff(timestamp_us) <= 0):
        raise ValueError("timestamp_us must be strictly increasing")
    if np.any(timestamp_us < TRAIN_START_US) or np.any(timestamp_us >= TRAIN_END_US):
        raise ValueError("grid timestamps must stay inside the locked train interval")

    mid = np.asarray(grid["mid"], dtype=np.float64)
    if mid.ndim != 1:
        raise ValueError("mid must be one-dimensional")
    mid_source_us = _integer_vector("mid_source_us", grid["mid_source_us"])
    mid_missing = _bool_vector("mid_missing", grid["mid_missing"])
    cumulative = _integer_vector(
        "market_market_signed_trade_volume_cumulative",
        grid["market_market_signed_trade_volume_cumulative"],
    )
    trade_source_us = _integer_vector(
        "market_market_trade_source_us", grid["market_market_trade_source_us"]
    )
    trade_missing = _bool_vector(
        "market_market_trade_missing", grid["market_market_trade_missing"]
    )
    for name, values in (
        ("mid", mid),
        ("mid_source_us", mid_source_us),
        ("mid_missing", mid_missing),
        ("market_market_signed_trade_volume_cumulative", cumulative),
        ("market_market_trade_source_us", trade_source_us),
        ("market_market_trade_missing", trade_missing),
    ):
        _same_length(name, values, count)

    if np.any(~np.isfinite(mid[~mid_missing])):
        raise ValueError("present mid values must be finite")
    _validate_asof_source("mid_source_us", mid_source_us, timestamp_us, mid_missing)
    _validate_asof_source(
        "market_market_trade_source_us", trade_source_us, timestamp_us, trade_missing
    )

    block_names, block_starts, block_ends = _validate_blocks(blocks)
    block_index = np.searchsorted(block_starts, timestamp_us, side="right") - 1
    row_block_names = block_names[block_index]
    row_block_ends = block_ends[block_index]

    # The left endpoint is the last grid observation at or before t - 5 s.
    # No row or source after that cutoff can contribute to the flow feature.
    flow_start_us = timestamp_us - FLOW_WINDOW_US
    left_index = np.searchsorted(timestamp_us, flow_start_us, side="right") - 1
    left_safe = np.maximum(left_index, 0)
    has_left = left_index >= 0
    flow_missing = (
        trade_missing
        | trade_missing[left_safe]
        | ~has_left
        | (trade_source_us > timestamp_us)
        | (trade_source_us[left_safe] > flow_start_us)
    )
    flow_values = np.zeros(count, dtype=np.int64)
    valid_flow = ~flow_missing
    flow_values[valid_flow] = cumulative[valid_flow] - cumulative[left_safe[valid_flow]]
    left_grid_us = np.full(count, -1, dtype=np.int64)
    left_source_us = np.full(count, -1, dtype=np.int64)
    flow_source_us = np.full(count, -1, dtype=np.int64)
    left_grid_us[valid_flow] = timestamp_us[left_safe[valid_flow]]
    left_source_us[valid_flow] = trade_source_us[left_safe[valid_flow]]
    flow_source_us[valid_flow] = trade_source_us[valid_flow]

    base_mid_valid = ~mid_missing & (mid_source_us <= timestamp_us)
    result: dict[str, np.ndarray] = {
        "timestamp_us": timestamp_us.copy(),
        "block_id": row_block_names,
        "trade_flow_5s_signed_volume": flow_values,
        "trade_flow_5s_missing": flow_missing,
        "trade_flow_5s_start_us": flow_start_us,
        "trade_flow_5s_start_grid_us": left_grid_us,
        "trade_flow_5s_start_source_us": left_source_us,
        "trade_flow_5s_end_source_us": flow_source_us,
    }

    for horizon_name, horizon_us in HORIZONS_US:
        target_us = timestamp_us + horizon_us
        target_index = np.searchsorted(timestamp_us, target_us, side="right") - 1
        target_safe = np.maximum(target_index, 0)
        target_source_us = mid_source_us[target_safe]
        target_missing = (
            ~base_mid_valid
            | mid_missing[target_safe]
            | ~np.isfinite(mid[target_safe])
            | (target_index < np.arange(count))
            | (target_us >= row_block_ends)
            | (target_us >= TRAIN_END_US)
            | (target_source_us > target_us)
            | (target_source_us >= row_block_ends)
            | (target_source_us >= TRAIN_END_US)
        )
        changes = np.zeros(count, dtype=np.float64)
        valid_target = ~target_missing
        changes[valid_target] = mid[target_safe[valid_target]] - mid[valid_target]
        label_source_us = np.full(count, -1, dtype=np.int64)
        label_source_us[valid_target] = target_source_us[valid_target]
        result[f"mid_change_{horizon_name}"] = changes
        result[f"mid_change_{horizon_name}_missing"] = target_missing
        result[f"mid_change_{horizon_name}_target_us"] = target_us
        result[f"mid_change_{horizon_name}_source_us"] = label_source_us

    return result
