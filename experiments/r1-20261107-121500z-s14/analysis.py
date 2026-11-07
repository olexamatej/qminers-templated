"""Causal, risk-neutral diagnostics for the S14 mean-reversion hypothesis.

This module consumes an in-memory D02 grid. It deliberately performs no file
I/O, fitting, trading simulation, or data discovery.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence

import numpy as np
import pandas as pd


TRAIN_START_US = 8_661
TRAIN_END_US = 7_200_000_000
LOOKBACK_US = 60_000_000
HORIZONS_US = {
    "100ms": 100_000,
    "1s": 1_000_000,
    "5s": 5_000_000,
}

_GRID_COLUMNS = ("time_us", "source_time_us", "mid", "bid", "ask")


def _integer_bound(value: int, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, (int, np.integer)):
        raise TypeError(f"{name} must be an integer microsecond timestamp")
    return int(value)


def _numeric_values(
    values: pd.Series,
    name: str,
    *,
    allow_missing: bool,
    integer_microseconds: bool = False,
) -> np.ndarray:
    numeric = pd.to_numeric(values, errors="raise")
    result = numeric.to_numpy(dtype=np.float64, na_value=np.nan)
    if np.isinf(result).any():
        raise ValueError(f"{name} must not contain infinite values")
    if not allow_missing and not np.isfinite(result).all():
        raise ValueError(f"{name} must contain finite values")
    finite = np.isfinite(result)
    if integer_microseconds and np.any(result[finite] != np.floor(result[finite])):
        raise ValueError(f"{name} must contain integer microseconds")
    return result


def _validate_grid(
    grid: pd.DataFrame,
    *,
    train_start_us: int,
    train_end_us: int,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    if not isinstance(grid, pd.DataFrame):
        raise TypeError("grid must be a pandas DataFrame")
    missing = [column for column in _GRID_COLUMNS if column not in grid.columns]
    if missing:
        raise ValueError(f"grid is missing required columns: {', '.join(missing)}")

    start = _integer_bound(train_start_us, "train_start_us")
    end = _integer_bound(train_end_us, "train_end_us")
    if start >= end:
        raise ValueError("train_start_us must be less than train_end_us")

    time_values = _numeric_values(
        grid["time_us"], "time_us", allow_missing=False, integer_microseconds=True
    )
    times = time_values.astype(np.int64)
    if len(times) and (np.any(times < start) or np.any(times >= end)):
        raise ValueError("grid rows must lie inside the declared train interval")
    if len(times) > 1 and np.any(np.diff(times) <= 0):
        raise ValueError("time_us must be strictly increasing; preserve grid order")

    source_times = _numeric_values(
        grid["source_time_us"],
        "source_time_us",
        allow_missing=True,
        integer_microseconds=True,
    )
    finite_source = np.isfinite(source_times)
    if np.any(source_times[finite_source] > times[finite_source]):
        raise ValueError("source_time_us must be as-of the grid time")

    mids = _numeric_values(grid["mid"], "mid", allow_missing=True)
    if np.any(np.isfinite(mids) & ~finite_source):
        raise ValueError("a finite mid requires a finite source_time_us")
    bids = _numeric_values(grid["bid"], "bid", allow_missing=True)
    asks = _numeric_values(grid["ask"], "ask", allow_missing=True)
    return times, source_times, mids, bids, asks


def _validate_horizons(horizons_us: Mapping[str, int]) -> dict[str, int]:
    if not isinstance(horizons_us, Mapping) or not horizons_us:
        raise ValueError("horizons_us must be a non-empty name-to-duration mapping")
    result: dict[str, int] = {}
    for name, duration in horizons_us.items():
        if not isinstance(name, str) or not name or any(char.isspace() for char in name):
            raise ValueError("horizon names must be non-empty strings without spaces")
        if isinstance(duration, bool) or not isinstance(duration, (int, np.integer)):
            raise TypeError(f"horizon {name!r} must be an integer duration in us")
        duration = int(duration)
        if duration <= 0:
            raise ValueError(f"horizon {name!r} must be positive")
        result[name] = duration
    return result


def _duration_label(duration_us: int) -> str:
    if duration_us % 1_000_000 == 0:
        return f"{duration_us // 1_000_000}s"
    if duration_us % 1_000 == 0:
        return f"{duration_us // 1_000}ms"
    return f"{duration_us}us"


def prepare_features(
    grid: pd.DataFrame,
    *,
    lookback_us: int = LOOKBACK_US,
    train_start_us: int = TRAIN_START_US,
    train_end_us: int = TRAIN_END_US,
) -> pd.DataFrame:
    """Add the strictly past trailing-60s mean, scale, and S14 signal.

    At row time ``t``, the rolling window is ``[t - lookback_us, t)``. The
    current mid and every later row are excluded. The scale is the population
    standard deviation of the same past mids; it is a rolling normalization,
    not a fitted transform. Rows before a full warm-up, with fewer than two
    usable past mids, or with a zero past scale receive NaN features.
    """
    lookback = _integer_bound(lookback_us, "lookback_us")
    if lookback <= 0:
        raise ValueError("lookback_us must be positive")
    times, _, mids, bids, asks = _validate_grid(
        grid,
        train_start_us=train_start_us,
        train_end_us=train_end_us,
    )

    count_rows = len(times)
    valid_mid = np.isfinite(mids)
    # Center before prefix sums so variance does not subtract large price levels.
    anchor_index = np.flatnonzero(valid_mid)
    anchor = mids[anchor_index[0]] if len(anchor_index) else 0.0
    centered = np.where(valid_mid, mids - anchor, 0.0)
    prefix_sum = np.concatenate(([0.0], np.cumsum(centered, dtype=np.float64)))
    prefix_square = np.concatenate(
        ([0.0], np.cumsum(centered * centered, dtype=np.float64))
    )
    prefix_count = np.concatenate(([0], np.cumsum(valid_mid, dtype=np.int64)))

    positions = np.arange(count_rows, dtype=np.int64)
    left = np.searchsorted(times, times - lookback, side="left")
    history_count = prefix_count[positions] - prefix_count[left]
    sum_centered = prefix_sum[positions] - prefix_sum[left]
    sum_square = prefix_square[positions] - prefix_square[left]

    past_mean = np.full(count_rows, np.nan, dtype=np.float64)
    past_std = np.full(count_rows, np.nan, dtype=np.float64)
    deviation = np.full(count_rows, np.nan, dtype=np.float64)
    deviation_z = np.full(count_rows, np.nan, dtype=np.float64)

    warm = np.zeros(count_rows, dtype=bool)
    if count_rows:
        warm = times - times[0] >= lookback
    usable_history = warm & (history_count >= 2)
    past_mean[usable_history] = (
        anchor + sum_centered[usable_history] / history_count[usable_history]
    )
    variance = np.zeros(count_rows, dtype=np.float64)
    variance[usable_history] = (
        sum_square[usable_history] / history_count[usable_history]
        - (sum_centered[usable_history] / history_count[usable_history]) ** 2
    )
    past_std[usable_history] = np.sqrt(np.maximum(variance[usable_history], 0.0))

    signal_rows = usable_history & valid_mid
    deviation[signal_rows] = mids[signal_rows] - past_mean[signal_rows]
    normalizable = signal_rows & (past_std > 0.0)
    deviation_z[normalizable] = deviation[normalizable] / past_std[normalizable]

    result = grid.copy()
    spread = np.full(count_rows, np.nan, dtype=np.float64)
    valid_quotes = np.isfinite(bids) & np.isfinite(asks)
    spread[valid_quotes] = asks[valid_quotes] - bids[valid_quotes]
    result["spread_ticks"] = spread
    suffix = _duration_label(lookback)
    result[f"history_count_{suffix}"] = history_count
    result[f"past_mid_mean_{suffix}"] = past_mean
    result[f"past_mid_std_{suffix}"] = past_std
    result[f"deviation_from_past_mean_{suffix}"] = deviation
    result["deviation_z"] = deviation_z
    result["contrarian_signal"] = -deviation_z
    return result


def add_forward_targets(
    features: pd.DataFrame,
    *,
    horizons_us: Mapping[str, int] = HORIZONS_US,
    train_start_us: int = TRAIN_START_US,
    train_end_us: int = TRAIN_END_US,
) -> pd.DataFrame:
    """Attach exact-grid future-mid deltas, purged at the train boundary.

    A target is present only when ``t + horizon`` is an exact grid timestamp,
    both mids exist, and the target timestamp and its source are before the
    exclusive train end. Missing target timestamps are never forward-filled.
    """
    times, source_times, mids, _, _ = _validate_grid(
        features,
        train_start_us=train_start_us,
        train_end_us=train_end_us,
    )
    horizons = _validate_horizons(horizons_us)
    end = _integer_bound(train_end_us, "train_end_us")
    result = features.copy()
    row_positions = np.arange(len(times), dtype=np.int64)

    for name, duration in horizons.items():
        target_times = times + duration
        target_indices = np.searchsorted(times, target_times, side="left")
        in_grid = target_indices < len(times)
        exact = np.zeros(len(times), dtype=bool)
        exact[in_grid] = times[target_indices[in_grid]] == target_times[in_grid]
        before_end = target_times < end
        valid_target_row = exact & before_end
        candidate_rows = row_positions[valid_target_row]
        candidate_indices = target_indices[valid_target_row]

        target_mid = np.full(len(times), np.nan, dtype=np.float64)
        target_source = np.full(len(times), np.nan, dtype=np.float64)
        target_delta = np.full(len(times), np.nan, dtype=np.float64)
        finite_future_mid = np.isfinite(mids[candidate_indices])
        target_mid[candidate_rows[finite_future_mid]] = mids[
            candidate_indices[finite_future_mid]
        ]
        target_source[candidate_rows[finite_future_mid]] = source_times[
            candidate_indices[finite_future_mid]
        ]

        valid_label = finite_future_mid & np.isfinite(mids[candidate_rows])
        valid_label &= np.isfinite(source_times[candidate_indices])
        valid_label &= source_times[candidate_indices] < end
        label_rows = candidate_rows[valid_label]
        target_delta[label_rows] = (
            mids[target_indices[label_rows]] - mids[label_rows]
        )

        result[f"target_time_us_{name}"] = target_times
        result[f"target_mid_{name}"] = target_mid
        result[f"target_source_time_us_{name}"] = target_source
        result[f"target_delta_mid_{name}"] = target_delta
    return result


def summarize_by_block(
    analysis: pd.DataFrame,
    block_ids: Sequence[object],
    *,
    spread_ticks: Sequence[object] | None = None,
    expected_blocks: Iterable[object] | None = None,
    horizons_us: Mapping[str, int] = HORIZONS_US,
) -> pd.DataFrame:
    """Return per-block risk-neutral forecast diagnostics for each horizon.

    ``block_ids`` must come from the frozen S13/D06 block assignment. This
    function never creates or tunes time blocks from observed outcomes.
    Positive ``pearson_r`` and ``mean_signed_move`` favor mean reversion.
    """
    if not isinstance(analysis, pd.DataFrame):
        raise TypeError("analysis must be a pandas DataFrame")
    if "deviation_z" not in analysis:
        raise ValueError("analysis is missing deviation_z; call prepare_features")
    blocks = np.asarray(block_ids, dtype=object)
    if blocks.ndim != 1 or len(blocks) != len(analysis):
        raise ValueError("block_ids must contain one frozen block label per row")
    if pd.isna(blocks).any():
        raise ValueError("block_ids must not contain missing labels")

    horizons = _validate_horizons(horizons_us)
    for name in horizons:
        if f"target_delta_mid_{name}" not in analysis:
            raise ValueError(
                f"analysis is missing target_delta_mid_{name}; call add_forward_targets"
            )

    observed = list(dict.fromkeys(blocks.tolist()))
    block_order = (
        list(dict.fromkeys(expected_blocks))
        if expected_blocks is not None
        else observed
    )
    if any(pd.isna(block) for block in block_order):
        raise ValueError("expected_blocks must not contain missing labels")
    if any(block not in block_order for block in observed):
        raise ValueError("expected_blocks omits an observed block label")

    if spread_ticks is None:
        if "spread_ticks" not in analysis:
            raise ValueError("analysis is missing spread_ticks; call prepare_features")
        spread_values = _numeric_values(
            analysis["spread_ticks"], "spread_ticks", allow_missing=True
        )
    else:
        if len(spread_ticks) != len(analysis):
            raise ValueError("spread_ticks must contain one value per row")
        spread_values = _numeric_values(
            pd.Series(spread_ticks), "spread_ticks", allow_missing=True
        )

    signal_values = _numeric_values(
        analysis["deviation_z"], "deviation_z", allow_missing=True
    )
    output: list[dict[str, object]] = []
    for block in block_order:
        block_mask = blocks == block
        block_spreads = spread_values[block_mask]
        finite_spreads = np.isfinite(block_spreads)
        block_groups: list[tuple[str, float, np.ndarray]] = [
            ("all", np.nan, np.ones(int(block_mask.sum()), dtype=bool))
        ]
        for value in np.unique(block_spreads[finite_spreads]):
            block_groups.append(("value", float(value), block_spreads == value))
        if np.any(~finite_spreads):
            block_groups.append(("missing", np.nan, ~finite_spreads))
        block_spread_missing_rate = (
            1.0 - float(finite_spreads.mean()) if len(block_spreads) else np.nan
        )

        block_signal = -signal_values[block_mask]
        for name in horizons:
            target = _numeric_values(
                analysis.loc[block_mask, f"target_delta_mid_{name}"],
                f"target_delta_mid_{name}",
                allow_missing=True,
            )
            for spread_group, spread_value, group_mask in block_groups:
                n_rows = int(group_mask.sum())
                signal = block_signal[group_mask]
                group_target = target[group_mask]
                valid_signal = np.isfinite(signal)
                valid_target = np.isfinite(group_target)
                scored = valid_signal & valid_target
                scored_signal = signal[scored]
                scored_target = group_target[scored]
                directional = scored_signal != 0.0

                correlation = np.nan
                if (
                    int(scored.sum()) >= 2
                    and np.std(scored_signal) > 0.0
                    and np.std(scored_target) > 0.0
                ):
                    correlation = float(
                        np.corrcoef(scored_signal, scored_target)[0, 1]
                    )

                mean_signed_move = np.nan
                hit_rate = np.nan
                if directional.any():
                    directional_signal = np.sign(scored_signal[directional])
                    directional_target = scored_target[directional]
                    mean_signed_move = float(
                        np.mean(directional_signal * directional_target)
                    )
                    hit = np.where(
                        directional_target == 0.0,
                        0.5,
                        directional_signal * directional_target > 0.0,
                    )
                    hit_rate = float(np.mean(hit))

                zero_rmse = np.nan
                mean_forward_delta = np.nan
                if int(scored.sum()):
                    zero_rmse = float(
                        np.sqrt(np.mean(scored_target * scored_target))
                    )
                    mean_forward_delta = float(np.mean(scored_target))

                output.append(
                    {
                        "block_id": block,
                        "horizon": name,
                        "spread_group": spread_group,
                        "spread_ticks": spread_value,
                        "n_rows": n_rows,
                        "n_feature": int(valid_signal.sum()),
                        "n_label": int(valid_target.sum()),
                        "n_scored": int(scored.sum()),
                        "n_directional": int(directional.sum()),
                        "feature_missing_rate": (
                            1.0 - float(valid_signal.mean()) if n_rows else np.nan
                        ),
                        "label_missing_rate": (
                            1.0 - float(valid_target.mean()) if n_rows else np.nan
                        ),
                        "joint_missing_rate": (
                            1.0 - float(scored.mean()) if n_rows else np.nan
                        ),
                        "spread_missing_rate": block_spread_missing_rate,
                        "pearson_r": correlation,
                        "mean_signed_move": mean_signed_move,
                        "directional_hit_rate": hit_rate,
                        "zero_predictor_rmse": zero_rmse,
                        "mean_forward_delta": mean_forward_delta,
                    }
                )
    return pd.DataFrame(output)
