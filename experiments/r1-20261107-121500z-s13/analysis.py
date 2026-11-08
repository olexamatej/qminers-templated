"""Prepare causal-grid momentum diagnostics for S13.

This module consumes an already-built D02 grid. It deliberately contains no
dataset loading or tape-scanning code; callers supply the causal grid.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import numpy as np
import pandas as pd


TRAIN_START_US = 8_661
TRAIN_END_US = 7_200_000_000
GRID_STEP_US = 100_000
HORIZONS_US = {
    "100ms": 100_000,
    "1s": 1_000_000,
    "5s": 5_000_000,
}
BLOCK_EDGES_US = (0, 2_400_000_000, 4_800_000_000, TRAIN_END_US)
UNCERTAINTY_BLOCK_US = 60_000_000
SPREAD_GROUPS = ("spread_1", "spread_2", "spread_3plus")

_REQUIRED_COLUMNS = ("time_us", "source_time_us", "mid", "bid", "ask")
_D02_REQUIRED_COLUMNS = (
    "timestamp_us",
    "source_timestamp_us",
    "mid",
    "bid",
    "ask",
    "bid_missing",
    "ask_missing",
)


def _d02_missing_flag(grid: pd.DataFrame, name: str) -> np.ndarray:
    values = grid[name]
    if values.isna().any():
        raise ValueError(f"D02 missingness flag {name!r} cannot be null")
    if pd.api.types.is_bool_dtype(values.dtype):
        return values.to_numpy(dtype=bool)
    try:
        numeric = pd.to_numeric(values, errors="raise").to_numpy(
            dtype=np.float64, na_value=np.nan
        )
    except (TypeError, ValueError) as exc:
        raise ValueError(f"D02 missingness flag {name!r} must contain 0 or 1") from exc
    if not np.isfinite(numeric).all() or not np.isin(numeric, (0, 1)).all():
        raise ValueError(f"D02 missingness flag {name!r} must contain 0 or 1")
    return numeric.astype(bool)


def project_d02_grid(grid: pd.DataFrame) -> pd.DataFrame:
    """Project D02's physical grid columns without filling or reordering rows."""
    if not isinstance(grid, pd.DataFrame):
        raise TypeError("grid must be a pandas DataFrame")
    missing = set(_D02_REQUIRED_COLUMNS) - set(grid.columns)
    if missing:
        raise ValueError(f"D02 grid is missing required columns: {sorted(missing)}")

    bid_missing = _d02_missing_flag(grid, "bid_missing")
    ask_missing = _d02_missing_flag(grid, "ask_missing")
    bid_is_missing = grid["bid"].isna().to_numpy()
    ask_is_missing = grid["ask"].isna().to_numpy()
    if not np.array_equal(bid_missing, bid_is_missing):
        raise ValueError("D02 bid_missing flag does not match missing bid values")
    if not np.array_equal(ask_missing, ask_is_missing):
        raise ValueError("D02 ask_missing flag does not match missing ask values")
    if ((bid_missing | ask_missing) & ~grid["mid"].isna().to_numpy()).any():
        raise ValueError("D02 mid must be missing when either side is missing")

    projected = grid.loc[:, list(_D02_REQUIRED_COLUMNS)].rename(
        columns={
            "timestamp_us": "time_us",
            "source_timestamp_us": "source_time_us",
        }
    )
    return projected.loc[:, list(_REQUIRED_COLUMNS)].copy()


def _numeric_column(grid: pd.DataFrame, name: str) -> np.ndarray:
    if name not in grid.columns:
        raise ValueError(f"causal grid is missing required column {name!r}")
    try:
        return pd.to_numeric(grid[name], errors="raise").to_numpy(
            dtype=np.float64, na_value=np.nan
        )
    except (TypeError, ValueError) as exc:
        raise ValueError(f"causal grid column {name!r} must be numeric") from exc


def _read_grid(grid: pd.DataFrame) -> dict[str, np.ndarray]:
    if not isinstance(grid, pd.DataFrame):
        raise TypeError("grid must be a pandas DataFrame")

    columns = {name: _numeric_column(grid, name) for name in _REQUIRED_COLUMNS}
    times_float = columns["time_us"]
    source_float = columns["source_time_us"]
    if len(times_float) == 0:
        raise ValueError("causal grid must contain at least one row")
    if not np.isfinite(times_float).all() or not np.equal(
        times_float, np.floor(times_float)
    ).all():
        raise ValueError("time_us must contain finite integer microseconds")

    times = times_float.astype(np.int64)
    if (times < 0).any() or (times >= TRAIN_END_US).any():
        raise ValueError("grid timestamps must stay before the exclusive train end")
    if (np.diff(times) <= 0).any():
        raise ValueError("grid rows must be strictly increasing and preserve row order")
    if len(times) > 1 and (np.diff(times) != GRID_STEP_US).any():
        raise ValueError("grid timestamps must be a complete 100ms lattice")

    source_present = np.isfinite(source_float)
    if source_present.any() and not np.equal(
        source_float[source_present], np.floor(source_float[source_present])
    ).all():
        raise ValueError("source_time_us must contain integer microseconds")
    source_times = source_float.copy()

    market_present = (
        np.isfinite(columns["mid"])
        | np.isfinite(columns["bid"])
        | np.isfinite(columns["ask"])
    )
    if (market_present & ~source_present).any():
        raise ValueError("source_time_us is required for every observed market row")
    if (source_times[source_present] > times[source_present]).any():
        raise ValueError("as-of source_time_us cannot be later than time_us")

    return {
        "time_us": times,
        "source_time_us": source_times,
        "source_present": source_present,
        "mid": columns["mid"],
        "bid": columns["bid"],
        "ask": columns["ask"],
    }


def _spread_groups(bid: np.ndarray, ask: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    spread = ask - bid
    quoted = np.isfinite(bid) & np.isfinite(ask) & (spread > 0)
    rounded = np.rint(spread[quoted])
    if not np.isclose(spread[quoted], rounded, rtol=0, atol=1e-9).all():
        raise ValueError("positive quoted spreads must be integer ticks")

    groups = np.full(len(spread), None, dtype=object)
    spread_ticks = np.full(len(spread), np.nan, dtype=np.float64)
    spread_ticks[quoted] = rounded
    groups[quoted & (spread_ticks == 1)] = SPREAD_GROUPS[0]
    groups[quoted & (spread_ticks == 2)] = SPREAD_GROUPS[1]
    groups[quoted & (spread_ticks >= 3)] = SPREAD_GROUPS[2]
    return spread_ticks, groups


def _exact_lookup(times: np.ndarray, query_times: np.ndarray) -> np.ndarray:
    """Return matching row indices, or -1 when a timestamp is absent."""
    indices = np.searchsorted(times, query_times, side="left")
    in_bounds = indices < len(times)
    matched = np.zeros(len(query_times), dtype=bool)
    matched[in_bounds] = times[indices[in_bounds]] == query_times[in_bounds]
    indices[~matched] = -1
    return indices


def prepare_momentum_rows(grid: pd.DataFrame) -> pd.DataFrame:
    """Build train-only momentum and forward-mid-change rows from a D02 grid.

    `momentum_1s` is mid(t) - mid(t - 1s). Targets are mid(t + h) - mid(t),
    requiring an exact grid timestamp and staying inside both the fixed 40-minute
    block and train interval. No interpolation or forward/back fill is used.
    """
    data = _read_grid(grid)
    times = data["time_us"]
    train_mask = times >= TRAIN_START_US
    row_indices = np.flatnonzero(train_mask)
    current_times = times[row_indices]
    current_mid = data["mid"][row_indices]

    block_indices = np.searchsorted(BLOCK_EDGES_US[1:], current_times, side="right")
    block_starts = np.asarray(BLOCK_EDGES_US, dtype=np.int64)[block_indices]
    block_ends = np.asarray(BLOCK_EDGES_US, dtype=np.int64)[block_indices + 1]

    prior_indices = _exact_lookup(times, current_times - 1_000_000)
    momentum = np.full(len(current_times), np.nan, dtype=np.float64)
    prior_found = prior_indices >= 0
    momentum_valid = prior_found & np.isfinite(current_mid)
    momentum_valid[prior_found] &= np.isfinite(data["mid"][prior_indices[prior_found]])
    momentum[momentum_valid] = (
        current_mid[momentum_valid]
        - data["mid"][prior_indices[momentum_valid]]
    )

    spread_ticks, groups = _spread_groups(
        data["bid"][row_indices], data["ask"][row_indices]
    )
    prepared: dict[str, Any] = {
        "time_us": current_times,
        "source_time_us": data["source_time_us"][row_indices],
        "mid": current_mid,
        "momentum_1s": momentum,
        "spread_ticks": spread_ticks,
        "spread_group": groups,
        "block_id": np.asarray([f"B{i + 1}" for i in block_indices], dtype=object),
        "block_start_us": block_starts,
        "block_end_us": block_ends,
    }

    for horizon_name, horizon_us in HORIZONS_US.items():
        target_times = current_times + horizon_us
        in_window = (target_times < block_ends) & (target_times < TRAIN_END_US)
        future_indices = _exact_lookup(times, target_times)
        target = np.full(len(current_times), np.nan, dtype=np.float64)
        future_found = future_indices >= 0
        valid = in_window & future_found & np.isfinite(current_mid)
        valid[future_found] &= np.isfinite(data["mid"][future_indices[future_found]])
        target[valid] = (
            data["mid"][future_indices[valid]] - current_mid[valid]
        )
        prepared[f"target_{horizon_name}"] = target
        prepared[f"target_{horizon_name}_in_window"] = in_window

    return pd.DataFrame(prepared)


def _pearson_correlation(left: np.ndarray, right: np.ndarray) -> float:
    if len(left) < 2:
        return float("nan")
    left_centered = left - left.mean()
    right_centered = right - right.mean()
    denominator = np.sqrt(
        np.dot(left_centered, left_centered)
        * np.dot(right_centered, right_centered)
    )
    if denominator == 0:
        return float("nan")
    return float(np.dot(left_centered, right_centered) / denominator)


def _jackknife_standard_error(
    clusters: np.ndarray,
    statistic: Callable[[np.ndarray], float],
) -> float | None:
    unique_clusters = np.unique(clusters)
    if len(unique_clusters) < 3:
        return None

    estimates: list[float] = []
    for cluster in unique_clusters:
        estimate = statistic(clusters != cluster)
        if not np.isfinite(estimate):
            return None
        estimates.append(float(estimate))

    values = np.asarray(estimates, dtype=np.float64)
    return float(
        np.sqrt(
            (len(values) - 1) / len(values)
            * np.square(values - values.mean()).sum()
        )
    )


def _count_true(values: np.ndarray) -> int:
    return int(np.count_nonzero(values))


def _summarize_group_horizon(
    rows: pd.DataFrame,
    horizon_name: str,
    block_start_us: int,
    spread_group: str,
) -> dict[str, Any]:
    signal = rows["momentum_1s"].to_numpy(dtype=np.float64)
    target = rows[f"target_{horizon_name}"].to_numpy(dtype=np.float64)
    in_window = rows[f"target_{horizon_name}_in_window"].to_numpy(dtype=bool)
    times = rows["time_us"].to_numpy(dtype=np.int64)

    valid_signal = np.isfinite(signal)
    valid_target = np.isfinite(target)
    valid_pairs = valid_signal & valid_target
    nonzero_signal = valid_signal & (signal != 0)
    nonzero_target = valid_target & (target != 0)
    signed_mask = valid_pairs & (signal != 0)
    signed_values = np.sign(signal[signed_mask]) * target[signed_mask]
    signed_clusters = (times[signed_mask] - block_start_us) // UNCERTAINTY_BLOCK_US

    def signed_mean(keep: np.ndarray) -> float:
        values = signed_values[keep]
        return float(values.mean()) if len(values) else float("nan")

    corr_clusters = (times[valid_pairs] - block_start_us) // UNCERTAINTY_BLOCK_US
    corr_signal = signal[valid_pairs]
    corr_target = target[valid_pairs]

    def correlation(keep: np.ndarray) -> float:
        return _pearson_correlation(corr_signal[keep], corr_target[keep])

    correlation_value = _pearson_correlation(corr_signal, corr_target)
    return {
        "horizon": horizon_name,
        "spread_group": spread_group,
        "grid_rows": int(len(rows)),
        "missing_momentum_count": int(np.count_nonzero(~valid_signal)),
        "zero_momentum_count": int(np.count_nonzero(valid_signal & (signal == 0))),
        "nonzero_momentum_count": int(np.count_nonzero(nonzero_signal)),
        "missing_target_count": int(np.count_nonzero(~valid_target)),
        "target_beyond_block_or_train_count": int(np.count_nonzero(~in_window)),
        "target_missing_data_count": int(np.count_nonzero(in_window & ~valid_target)),
        "zero_target_count": int(np.count_nonzero(valid_target & (target == 0))),
        "nonzero_target_count": int(np.count_nonzero(nonzero_target)),
        "correlation_sample_count": int(np.count_nonzero(valid_pairs)),
        "signed_mean_sample_count": int(np.count_nonzero(signed_mask)),
        "signed_mean_target_ticks": (
            float(signed_values.mean()) if len(signed_values) else None
        ),
        "signed_mean_se_60s_ticks": _jackknife_standard_error(
            signed_clusters, signed_mean
        ),
        "signed_mean_60s_cluster_count": int(len(np.unique(signed_clusters))),
        "momentum_target_correlation": (
            correlation_value if np.isfinite(correlation_value) else None
        ),
        "correlation_se_60s": _jackknife_standard_error(corr_clusters, correlation),
        "correlation_60s_cluster_count": int(len(np.unique(corr_clusters))),
    }


def summarize_momentum(prepared_rows: pd.DataFrame) -> dict[str, Any]:
    """Summarize signed markouts and correlations by block, spread, horizon."""
    required = {
        "time_us",
        "block_id",
        "block_start_us",
        "block_end_us",
        "spread_group",
        "momentum_1s",
        *(f"target_{h}" for h in HORIZONS_US),
        *(f"target_{h}_in_window" for h in HORIZONS_US),
    }
    missing = required - set(prepared_rows.columns)
    if missing:
        raise ValueError(f"prepared rows missing columns: {sorted(missing)}")

    blocks: list[dict[str, Any]] = []
    for block_number, (block_start, block_end) in enumerate(
        zip(BLOCK_EDGES_US[:-1], BLOCK_EDGES_US[1:]), start=1
    ):
        block_id = f"B{block_number}"
        block_rows = prepared_rows.loc[prepared_rows["block_id"] == block_id]
        momentum = block_rows["momentum_1s"].to_numpy(dtype=np.float64)
        spreads = block_rows["spread_group"].to_numpy(dtype=object)
        block_results: list[dict[str, Any]] = []
        for group in SPREAD_GROUPS:
            group_rows = block_rows.loc[block_rows["spread_group"] == group]
            for horizon_name in HORIZONS_US:
                block_results.append(
                    _summarize_group_horizon(
                        group_rows, horizon_name, block_start, group
                    )
                )

        blocks.append(
            {
                "block_id": block_id,
                "start_us": int(block_start),
                "end_us": int(block_end),
                "grid_rows": int(len(block_rows)),
                "missing_momentum_count": int(np.count_nonzero(~np.isfinite(momentum))),
                "zero_momentum_count": int(
                    np.count_nonzero(np.isfinite(momentum) & (momentum == 0))
                ),
                "nonzero_momentum_count": int(
                    np.count_nonzero(np.isfinite(momentum) & (momentum != 0))
                ),
                "missing_spread_count": int(np.count_nonzero(pd.isna(spreads))),
                "groups": block_results,
            }
        )

    return {
        "schema_version": "s13.momentum-summary.v1",
        "dataset": "362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940",
        "split": {"name": "train", "start_us": TRAIN_START_US, "end_us": TRAIN_END_US},
        "signal": "mid(t) - mid(t - 1s)",
        "target": "mid(t + horizon) - mid(t)",
        "target_units": "ticks",
        "spread_groups": list(SPREAD_GROUPS),
        "horizons_us": dict(HORIZONS_US),
        "uncertainty": (
            "delete-one non-overlapping 60s temporal-block jackknife standard error; "
            "null when fewer than 3 usable clusters or a replicate is undefined"
        ),
        "blocks": blocks,
    }


def analyze_momentum(grid: pd.DataFrame) -> dict[str, Any]:
    """Convenience consumer returning summaries without writing any artifacts."""
    return summarize_momentum(prepare_momentum_rows(grid))
