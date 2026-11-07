"""Pure diagnostics for the D02 causal 100 ms train grid."""

from collections.abc import Iterable, Mapping
from math import isfinite, sqrt
from numbers import Integral, Real


TRAIN_START_US = 8_661
TRAIN_END_US = 7_200_000_000
GRID_INTERVAL_US = 100_000
HORIZONS_US = (100_000, 1_000_000, 5_000_000)
DEFAULT_ACF_LAGS = 10

GRID_TIME_FIELD = "grid_time_us"
SOURCE_TIME_FIELD = "source_time_us"
FEATURE_FIELDS = (
    "mid",
    "bid",
    "ask",
    "bid_qty",
    "ask_qty",
    "bid_depth_1",
    "bid_depth_2",
    "bid_depth_3",
    "bid_depth_4",
    "bid_depth_5",
    "ask_depth_1",
    "ask_depth_2",
    "ask_depth_3",
    "ask_depth_4",
    "ask_depth_5",
    "event_ofi_cum",
    "market_signed_trade_volume_cum",
)

# These are nominal 40-minute buckets anchored at the epoch. The first bucket
# is clipped to the locked train start, which is 8.661 ms after the epoch.
BLOCK_EDGES_US = (TRAIN_START_US, 2_400_000_000, 4_800_000_000, TRAIN_END_US)
BLOCK_IDS = ("train-40m-1", "train-40m-2", "train-40m-3")


def _as_int(value: object, field: str) -> int:
    if isinstance(value, bool) or not isinstance(value, Integral):
        raise ValueError(f"{field} must be an integer timestamp")
    return int(value)


def _is_missing(value: object) -> bool:
    if value is None:
        return True
    if isinstance(value, Real):
        return not isfinite(float(value))
    return False


def _as_value(value: object, field: str, row_index: int) -> float | None:
    if _is_missing(value):
        return None
    if isinstance(value, bool) or not isinstance(value, Real):
        raise ValueError(f"row {row_index}: {field} must be numeric or missing")
    result = float(value)
    if not isfinite(result):
        return None
    return result


def _validated_rows(rows: Iterable[Mapping[str, object]]) -> list[dict[str, object]]:
    validated: list[dict[str, object]] = []
    previous_time: int | None = None

    for row_index, raw_row in enumerate(rows):
        if not isinstance(raw_row, Mapping):
            raise ValueError(f"row {row_index} must be a mapping")

        grid_time = _as_int(raw_row.get(GRID_TIME_FIELD), GRID_TIME_FIELD)
        source_time = _as_int(raw_row.get(SOURCE_TIME_FIELD), SOURCE_TIME_FIELD)
        if not TRAIN_START_US <= grid_time < TRAIN_END_US:
            raise ValueError(
                f"row {row_index}: {GRID_TIME_FIELD} outside locked train interval"
            )
        if source_time > grid_time:
            raise ValueError(
                f"row {row_index}: source_time_us exceeds grid_time_us"
            )
        if previous_time is not None and grid_time <= previous_time:
            raise ValueError("grid rows must be strictly increasing; input order is preserved")
        previous_time = grid_time

        missingness = raw_row.get("missingness")
        if not isinstance(missingness, Mapping):
            raise ValueError(f"row {row_index}: missingness must map feature names to booleans")
        if set(missingness) != set(FEATURE_FIELDS):
            raise ValueError(f"row {row_index}: missingness keys do not match D02 fields")

        row = dict(raw_row)
        row[GRID_TIME_FIELD] = grid_time
        row[SOURCE_TIME_FIELD] = source_time
        for field in FEATURE_FIELDS:
            if field not in raw_row:
                raise ValueError(f"row {row_index}: missing D02 field {field}")
            value = _as_value(raw_row[field], field, row_index)
            flag = missingness[field]
            if not isinstance(flag, bool):
                raise ValueError(f"row {row_index}: missingness[{field}] must be boolean")
            if flag != (value is None):
                raise ValueError(
                    f"row {row_index}: missingness[{field}] disagrees with the field value"
                )
            row[field] = value
        validated.append(row)

    if not validated:
        raise ValueError("causal grid must contain at least one row")
    return validated


def _block_index(grid_time_us: int) -> int:
    for index in range(len(BLOCK_IDS)):
        if BLOCK_EDGES_US[index] <= grid_time_us < BLOCK_EDGES_US[index + 1]:
            return index
    raise ValueError("grid time falls outside the three locked train blocks")


def _missingness(rows: list[dict[str, object]]) -> dict[str, object]:
    by_field: dict[str, object] = {}
    for field in FEATURE_FIELDS:
        missing_count = sum(row[field] is None for row in rows)
        by_field[field] = {
            "missing_rows": missing_count,
            "observed_rows": len(rows) - missing_count,
            "missing_rate": missing_count / len(rows) if rows else None,
        }
    return {"grid_rows": len(rows), "fields": by_field}


def _acf_for_groups(
    groups: list[list[dict[str, float | int]]], max_lag: int
) -> list[dict[str, float | int | None]]:
    group_means: list[float] = []
    denominator = 0.0
    for group in groups:
        if not group:
            group_means.append(0.0)
            continue
        mean = sum(float(item["value"]) for item in group) / len(group)
        group_means.append(mean)
        denominator += sum((float(item["value"]) - mean) ** 2 for item in group)

    output: list[dict[str, float | int | None]] = []
    for lag in range(1, max_lag + 1):
        lag_us = lag * GRID_INTERVAL_US
        pair_count = 0
        numerator = 0.0
        for group, mean in zip(groups, group_means):
            by_time = {int(item["time_us"]): float(item["value"]) for item in group}
            for item in group:
                next_value = by_time.get(int(item["time_us"]) + lag_us)
                if next_value is None:
                    continue
                value = float(item["value"])
                numerator += (value - mean) * (next_value - mean)
                pair_count += 1
        coefficient = numerator / denominator if denominator > 0.0 else None
        output.append(
            {
                "lag_grid_steps": lag,
                "lag_us": lag_us,
                "pair_count": pair_count,
                "coefficient": coefficient,
            }
        )
    return output


def _return_summary(
    labels: list[dict[str, float | int]],
    acf_groups: list[list[dict[str, float | int]]],
    max_acf_lag: int,
) -> dict[str, object]:
    values = [float(label["value"]) for label in labels]
    if values:
        mean = sum(values) / len(values)
        stdev = sqrt(sum((value - mean) ** 2 for value in values) / len(values))
    else:
        mean = None
        stdev = None
    return {
        "label_count": len(labels),
        "mean_simple_return": mean,
        "stdev_simple_return": stdev,
        "acf_within_time_blocks": _acf_for_groups(acf_groups, max_acf_lag),
    }


def analyze_grid(
    rows: Iterable[Mapping[str, object]],
    *,
    horizons_us: tuple[int, ...] = HORIZONS_US,
    max_acf_lag: int = DEFAULT_ACF_LAGS,
) -> dict[str, object]:
    """Summarize causal features and purged forward mid returns.

    Returns use exact grid endpoints at t+h. A label is retained only when its
    endpoint and endpoint source time remain strictly before both the current
    40-minute block boundary and the locked train end.
    """
    if not horizons_us or any(
        isinstance(horizon, bool)
        or not isinstance(horizon, Integral)
        or horizon <= 0
        or horizon % GRID_INTERVAL_US != 0
        for horizon in horizons_us
    ):
        raise ValueError("horizons must be positive integer multiples of 100 ms")
    if len(set(horizons_us)) != len(horizons_us):
        raise ValueError("horizons must be unique")
    if isinstance(max_acf_lag, bool) or not isinstance(max_acf_lag, Integral) or max_acf_lag < 1:
        raise ValueError("max_acf_lag must be a positive integer")

    validated = _validated_rows(rows)
    by_time = {int(row[GRID_TIME_FIELD]): row for row in validated}
    block_rows: list[list[dict[str, object]]] = [[] for _ in BLOCK_IDS]
    for row in validated:
        block_rows[_block_index(int(row[GRID_TIME_FIELD]))].append(row)

    labels_by_horizon_block: dict[int, list[list[dict[str, float | int]]]] = {
        int(horizon): [[] for _ in BLOCK_IDS] for horizon in horizons_us
    }
    drops_by_horizon_block: dict[int, list[dict[str, int]]] = {
        int(horizon): [
            {
                "purged_cross_block_or_train_end": 0,
                "missing_exact_target_grid": 0,
                "missing_mid": 0,
                "zero_base_mid": 0,
            }
            for _ in BLOCK_IDS
        ]
        for horizon in horizons_us
    }

    for row in validated:
        start_time = int(row[GRID_TIME_FIELD])
        block_index = _block_index(start_time)
        block_end = BLOCK_EDGES_US[block_index + 1]
        base_mid = row["mid"]
        for horizon in horizons_us:
            horizon = int(horizon)
            target_time = start_time + horizon
            drop_counts = drops_by_horizon_block[horizon][block_index]

            # This check precedes target lookup, so an adjacent block cannot
            # supply a label for the preceding block.
            if target_time >= block_end or target_time >= TRAIN_END_US:
                drop_counts["purged_cross_block_or_train_end"] += 1
                continue
            target = by_time.get(target_time)
            if target is None:
                drop_counts["missing_exact_target_grid"] += 1
                continue
            label_source_time = int(target[SOURCE_TIME_FIELD])
            if label_source_time >= block_end or label_source_time >= TRAIN_END_US:
                drop_counts["purged_cross_block_or_train_end"] += 1
                continue
            target_mid = target["mid"]
            if base_mid is None or target_mid is None:
                drop_counts["missing_mid"] += 1
                continue
            if float(base_mid) == 0.0:
                drop_counts["zero_base_mid"] += 1
                continue

            labels_by_horizon_block[horizon][block_index].append(
                {
                    "time_us": start_time,
                    "value": float(target_mid) / float(base_mid) - 1.0,
                }
            )

    overall_returns: dict[str, object] = {}
    block_outputs: list[dict[str, object]] = []
    for block_index, block_id in enumerate(BLOCK_IDS):
        block_return_outputs: dict[str, object] = {}
        block_drops: dict[str, object] = {}
        for horizon in horizons_us:
            labels = labels_by_horizon_block[int(horizon)][block_index]
            block_return_outputs[str(horizon)] = _return_summary(
                labels, [labels], int(max_acf_lag)
            )
            block_drops[str(horizon)] = drops_by_horizon_block[int(horizon)][block_index]
        block_outputs.append(
            {
                "block_id": block_id,
                "start_us": BLOCK_EDGES_US[block_index],
                "end_us_exclusive": BLOCK_EDGES_US[block_index + 1],
                "grid_rows": len(block_rows[block_index]),
                "missingness": _missingness(block_rows[block_index]),
                "returns": block_return_outputs,
                "dropped_labels": block_drops,
            }
        )

    for horizon in horizons_us:
        groups = labels_by_horizon_block[int(horizon)]
        all_labels = [label for group in groups for label in group]
        overall_returns[str(horizon)] = _return_summary(
            all_labels, groups, int(max_acf_lag)
        )

    return {
        "schema_version": 1,
        "train_interval_us": {
            "start_inclusive": TRAIN_START_US,
            "end_exclusive": TRAIN_END_US,
        },
        "grid_interval_us": GRID_INTERVAL_US,
        "grid_rows": len(validated),
        "source_time_rule": "source_time_us <= grid_time_us for every row",
        "horizons_us": [int(horizon) for horizon in horizons_us],
        "return_definition": "mid(t+h) / mid(t) - 1 at exact grid endpoints",
        "acf_definition": {
            "max_lag_grid_steps": int(max_acf_lag),
            "lag_interval_us": GRID_INTERVAL_US,
            "centering": "within each time block; pooled numerator and variance",
            "independent_event_claim": False,
        },
        "block_definition": {
            "nominal_width_us": 2_400_000_000,
            "anchor_us": 0,
            "edges_us": list(BLOCK_EDGES_US),
            "first_block_clipped_to_train_start": True,
        },
        "missingness": _missingness(validated),
        "returns": overall_returns,
        "blocks": block_outputs,
        "annualized": False,
    }
