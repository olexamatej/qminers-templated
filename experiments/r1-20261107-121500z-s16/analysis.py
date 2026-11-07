"""Prepare paired, regime-conditioned signal diagnostics from the D02 train grid.

This module consumes the later immutable D02 grid artifact. It does not read the
Round 1 tape, fit a strategy, or make a trading/PnL claim.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

import numpy as np


DATASET_ID = "362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940"
TRAIN_START_US = 8_661
TRAIN_END_US = 7_200_000_000
GRID_INTERVAL_US = 100_000
VOLATILITY_WINDOW_US = 60_000_000
VOLATILITY_WINDOW_STEPS = VOLATILITY_WINDOW_US // GRID_INTERVAL_US
VOLATILITY_MIN_VALID_RETURNS = VOLATILITY_WINDOW_STEPS // 2
SIGNAL_LOOKBACK_US = 1_000_000
SIGNAL_LOOKBACK_STEPS = SIGNAL_LOOKBACK_US // GRID_INTERVAL_US
HORIZONS_US = (100_000, 1_000_000, 5_000_000)
SPREAD_GROUPS = ("1", "2", "3+")
VOLATILITY_GROUPS = ("low", "high")
DEFAULT_SMALL_N = 30

_REQUIRED_COLUMNS = (
    "time_us",
    "mid",
    "bid",
    "ask",
    "bid_qty",
    "ask_qty",
    "event_ofi_cumulative",
)
_SIGNAL_NAMES = (
    "touch_imbalance",
    "event_ofi_1s",
    "momentum_1s_ticks",
    "reversion_1s_ticks",
)


def analyze_grid(
    columns: Mapping[str, Sequence[float]], *, small_n: int = DEFAULT_SMALL_N
) -> dict[str, Any]:
    """Return all predeclared spread/volatility/horizon paired summaries.

    The input is a row-ordered, 100 ms as-of grid restricted to the locked
    Round 1 train interval. `source_time_us` is the common as-of source clock;
    callers may instead provide `<field>_source_time_us` for any field. The
    per-field form takes precedence and supports artifacts with distinct source
    timestamps. Missing values are represented by NaN.
    """
    if not isinstance(columns, Mapping):
        raise TypeError("columns must be a mapping of column names to sequences")
    if not isinstance(small_n, int) or isinstance(small_n, bool) or small_n < 1:
        raise ValueError("small_n must be a positive integer")

    missing = [name for name in _REQUIRED_COLUMNS if name not in columns]
    if missing:
        raise ValueError(f"missing required columns: {', '.join(missing)}")

    values = {name: _as_float_array(columns[name], name) for name in _REQUIRED_COLUMNS}
    lengths = {len(value) for value in values.values()}
    for name in _source_column_names(columns):
        values[name] = _as_float_array(columns[name], name)
        lengths.add(len(values[name]))
    if len(lengths) != 1:
        raise ValueError("all input columns must have the same row count")

    times_raw = values["time_us"]
    if np.any(~np.isfinite(times_raw)) or np.any(times_raw != np.floor(times_raw)):
        raise ValueError("time_us must contain finite integer timestamps")
    times = times_raw.astype(np.int64, copy=False)
    if len(times) and (times[0] < TRAIN_START_US or times[-1] >= TRAIN_END_US):
        raise ValueError("grid rows must stay inside the locked train interval")
    if len(times) > 1:
        deltas = np.diff(times)
        if np.any(deltas != GRID_INTERVAL_US):
            raise ValueError("time_us must be strictly ordered on a 100 ms grid")

    for field in _REQUIRED_COLUMNS[1:]:
        _validate_asof_source(columns, values, field, times)

    mid = values["mid"]
    bid = values["bid"]
    ask = values["ask"]
    bid_qty = values["bid_qty"]
    ask_qty = values["ask_qty"]
    ofi = values["event_ofi_cumulative"]

    spread_group, valid_spread = _spread_groups(bid, ask)
    volatility = _trailing_realized_volatility(mid)
    valid_volatility = np.isfinite(volatility)
    vol_threshold = float(np.median(volatility[valid_volatility])) if np.any(valid_volatility) else None
    vol_group = np.full(len(times), "", dtype=object)
    if vol_threshold is not None:
        vol_group[valid_volatility & (volatility <= vol_threshold)] = "low"
        vol_group[valid_volatility & (volatility > vol_threshold)] = "high"

    touch_denominator = bid_qty + ask_qty
    touch_valid = (
        np.isfinite(bid_qty)
        & np.isfinite(ask_qty)
        & (bid_qty >= 0)
        & (ask_qty >= 0)
        & (touch_denominator > 0)
    )
    touch = np.full(len(times), np.nan)
    touch[touch_valid] = (bid_qty[touch_valid] - ask_qty[touch_valid]) / touch_denominator[touch_valid]

    midpoint_delta = _lagged_difference(mid, SIGNAL_LOOKBACK_STEPS)
    ofi_delta = _lagged_difference(ofi, SIGNAL_LOOKBACK_STEPS)
    signals = {
        "touch_imbalance": touch,
        "event_ofi_1s": ofi_delta,
        "momentum_1s_ticks": midpoint_delta,
        "reversion_1s_ticks": -midpoint_delta,
    }

    spread_masks = {
        "1": valid_spread & (spread_group == "1"),
        "2": valid_spread & (spread_group == "2"),
        "3+": valid_spread & (spread_group == "3+"),
    }
    vol_masks = {name: vol_group == name for name in VOLATILITY_GROUPS}
    group_rows = {
        (spread, vol): spread_mask & vol_mask
        for spread, spread_mask in spread_masks.items()
        for vol, vol_mask in vol_masks.items()
    }

    paired_groups: list[dict[str, Any]] = []
    for horizon_us in HORIZONS_US:
        labels = _forward_mid_change(mid, times, horizon_us, columns, values)
        for spread in SPREAD_GROUPS:
            for vol in VOLATILITY_GROUPS:
                assigned = group_rows[(spread, vol)]
                assigned_n = int(np.count_nonzero(assigned))
                complete = assigned.copy()
                missing_by_field: dict[str, int] = {}
                for name, signal in signals.items():
                    valid = np.isfinite(signal)
                    missing_by_field[name] = int(np.count_nonzero(assigned & ~valid))
                    complete &= valid
                valid_label = np.isfinite(labels)
                missing_by_field["forward_mid_change_ticks"] = int(
                    np.count_nonzero(assigned & ~valid_label)
                )
                complete &= valid_label
                paired_n = int(np.count_nonzero(complete))
                metrics = {
                    name: _paired_metrics(signal[complete], labels[complete])
                    for name, signal in signals.items()
                }
                paired_groups.append(
                    {
                        "spread_group": spread,
                        "volatility_group": vol,
                        "horizon_us": horizon_us,
                        "assigned_n": assigned_n,
                        "paired_n": paired_n,
                        "small_n": paired_n < small_n,
                        "missing_by_field": missing_by_field,
                        "signals": metrics,
                    }
                )

    return {
        "schema_version": 1,
        "experiment_id": "r1-20261107-121500z-s16",
        "dataset_id": DATASET_ID,
        "train_interval_us": [TRAIN_START_US, TRAIN_END_US],
        "grid_interval_us": GRID_INTERVAL_US,
        "input_rows": len(times),
        "volatility": {
            "definition": "sqrt(sum of squared 100 ms log-mid returns in the trailing 60 s)",
            "minimum_valid_returns": VOLATILITY_MIN_VALID_RETURNS,
            "valid_rows": int(np.count_nonzero(valid_volatility)),
            "threshold_method": "median over valid volatility values in this train-only input",
            "threshold": vol_threshold,
            "tie_assignment": "low (volatility <= median)",
        },
        "definitions": {
            "spread_groups_ticks": {"1": "spread == 1", "2": "spread == 2", "3+": "spread >= 3"},
            "touch_imbalance": "(bid_qty - ask_qty) / (bid_qty + ask_qty); missing when either size is missing or total size is zero",
            "event_ofi_1s": "event OFI cumulative(t) - event OFI cumulative(t - 1 s)",
            "momentum_1s_ticks": "mid(t) - mid(t - 1 s)",
            "reversion_1s_ticks": "-momentum_1s_ticks",
            "forward_mid_change_ticks": "mid(t + horizon) - mid(t), using the first grid row at or after t + horizon; unavailable without an in-train source",
            "paired_rows": "one complete-case row set shared by all four signals within each spread/volatility/horizon cell",
            "correlation": "Pearson correlation between signal and forward mid change; null for fewer than two rows or constant input",
            "directional_mean_ticks": "mean(sign(signal) * forward mid change) over paired rows; zero signal contributes zero",
            "small_n_threshold": small_n,
        },
        "unassigned_rows": {
            "missing_or_invalid_spread": int(len(times) - np.count_nonzero(valid_spread)),
            "missing_volatility": int(len(times) - np.count_nonzero(valid_volatility)),
        },
        "groups": paired_groups,
    }


def _as_float_array(values: Sequence[float], name: str) -> np.ndarray:
    try:
        result = np.asarray(values, dtype=np.float64)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be numeric") from exc
    if result.ndim != 1:
        raise ValueError(f"{name} must be one-dimensional")
    return result


def _source_column_names(columns: Mapping[str, Sequence[float]]) -> tuple[str, ...]:
    return tuple(
        name for name in columns if name == "source_time_us" or name.endswith("_source_time_us")
    )


def _source_times(columns: Mapping[str, Sequence[float]], values: Mapping[str, np.ndarray], field: str) -> np.ndarray:
    specific = f"{field}_source_time_us"
    if specific in values:
        return values[specific]
    if "source_time_us" in values:
        return values["source_time_us"]
    raise ValueError(f"provide source_time_us or {specific}")


def _validate_asof_source(
    columns: Mapping[str, Sequence[float]], values: Mapping[str, np.ndarray], field: str, times: np.ndarray
) -> None:
    field_values = values[field]
    sources = _source_times(columns, values, field)
    present = np.isfinite(field_values)
    if np.any(present & ~np.isfinite(sources)):
        raise ValueError(f"finite {field} values require finite source timestamps")
    finite_sources = sources[np.isfinite(sources)]
    if np.any(finite_sources != np.floor(finite_sources)):
        raise ValueError(f"{field} source timestamps must be integer microseconds")
    if np.any(present & (sources > times)):
        raise ValueError(f"{field} source timestamps must be as-of or before grid time")
    if np.any(present & (sources >= TRAIN_END_US)):
        raise ValueError(f"{field} sources must remain before the train boundary")


def _spread_groups(bid: np.ndarray, ask: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    spread = ask - bid
    valid = np.isfinite(bid) & np.isfinite(ask) & np.isfinite(spread) & (spread >= 1)
    rounded = np.rint(spread)
    valid &= np.isclose(spread, rounded, rtol=0.0, atol=1e-9)
    groups = np.full(len(spread), "", dtype=object)
    groups[valid & (rounded == 1)] = "1"
    groups[valid & (rounded == 2)] = "2"
    groups[valid & (rounded >= 3)] = "3+"
    valid &= groups != ""
    return groups, valid


def _trailing_realized_volatility(mid: np.ndarray) -> np.ndarray:
    valid_mid = np.isfinite(mid) & (mid > 0)
    returns = np.full(len(mid), np.nan)
    adjacent = valid_mid[1:] & valid_mid[:-1]
    valid_indices = np.flatnonzero(adjacent) + 1
    returns[valid_indices] = np.log(mid[valid_indices] / mid[valid_indices - 1])
    squared = np.where(np.isfinite(returns), returns * returns, 0.0)
    counts = np.isfinite(returns).astype(np.int64)
    cumulative_squared = np.concatenate(([0.0], np.cumsum(squared)))
    cumulative_counts = np.concatenate(([0], np.cumsum(counts)))
    result = np.full(len(mid), np.nan)
    window = int(VOLATILITY_WINDOW_STEPS)
    if len(mid) <= window:
        return result
    ends = np.arange(window + 1, len(mid) + 1)
    starts = ends - window
    sums = cumulative_squared[ends] - cumulative_squared[starts]
    valid_counts = cumulative_counts[ends] - cumulative_counts[starts]
    accepted = valid_counts >= VOLATILITY_MIN_VALID_RETURNS
    indices = ends - 1
    result[indices[accepted]] = np.sqrt(sums[accepted])
    return result


def _lagged_difference(values: np.ndarray, steps: int) -> np.ndarray:
    result = np.full(len(values), np.nan)
    if len(values) <= steps:
        return result
    current = values[steps:]
    prior = values[:-steps]
    valid = np.isfinite(current) & np.isfinite(prior)
    target = np.arange(steps, len(values))[valid]
    result[target] = current[valid] - prior[valid]
    return result


def _forward_mid_change(
    mid: np.ndarray,
    times: np.ndarray,
    horizon_us: int,
    columns: Mapping[str, Sequence[float]],
    values: Mapping[str, np.ndarray],
) -> np.ndarray:
    result = np.full(len(mid), np.nan)
    step = horizon_us // GRID_INTERVAL_US
    indices = np.arange(len(mid) - step)
    target_indices = indices + step
    current_valid = np.isfinite(mid[indices]) & (mid[indices] > 0)
    target_valid = np.isfinite(mid[target_indices]) & (mid[target_indices] > 0)
    current_sources = _source_times(columns, values, "mid")[indices]
    target_sources = _source_times(columns, values, "mid")[target_indices]
    target_times = times[target_indices]
    current_valid &= np.isfinite(current_sources) & (current_sources <= times[indices])
    target_valid &= np.isfinite(target_sources) & (target_sources <= target_times)
    target_valid &= target_sources < TRAIN_END_US
    valid = current_valid & target_valid
    result[indices[valid]] = mid[target_indices[valid]] - mid[indices[valid]]
    return result


def _paired_metrics(signal: np.ndarray, label: np.ndarray) -> dict[str, Any]:
    n = len(signal)
    correlation: float | None = None
    if n >= 2 and np.ptp(signal) > 0 and np.ptp(label) > 0:
        candidate = float(np.corrcoef(signal, label)[0, 1])
        if np.isfinite(candidate):
            correlation = candidate
    directional = float(np.mean(np.sign(signal) * label)) if n else None
    return {
        "paired_n": n,
        "correlation": correlation,
        "directional_mean_ticks": directional,
        "nonzero_signal_n": int(np.count_nonzero(signal)) if n else 0,
    }
