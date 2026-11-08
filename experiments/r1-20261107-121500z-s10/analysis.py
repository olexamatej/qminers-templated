"""Prepared, tape-independent analysis for the S10 depth imbalance diagnostic.

The D02 artifact adapter is intentionally not guessed here.  Callers map each
100 ms D02 grid row to :class:`GridExample`, including the actual source time
used for each forward label.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import fsum, isfinite, sqrt
from typing import Iterable, Mapping


TRAIN_START_US = 8_661
TRAIN_END_US = 7_200_000_000
BLOCK_EDGES_US = (0, 2_400_000_000, 4_800_000_000, TRAIN_END_US)
HORIZONS_US = (100_000, 1_000_000, 5_000_000)
DEPTH_LEVELS = (1, 2, 3, 4, 5)


@dataclass(frozen=True)
class ForwardMove:
    """A D02 target move and the source timestamp used to form that target."""

    move: float | None
    source_time_us: int | None


@dataclass(frozen=True)
class GridExample:
    """Normalized view of one causal D02 grid row.

    Depth tuples contain individual queue quantities by price level, best to
    worse. Missing values are ``None``; an empty side is represented by zero.
    """

    time_us: int
    touch_bid_qty: float | None
    touch_ask_qty: float | None
    bid_qty_by_level: tuple[float | None, ...]
    ask_qty_by_level: tuple[float | None, ...]
    labels: Mapping[int, ForwardMove | None]


def _quantity(value: float | None) -> float | None:
    if value is None:
        return None
    quantity = float(value)
    if not isfinite(quantity):
        return None
    if quantity < 0:
        raise ValueError("book quantities must be non-negative")
    return quantity


def _imbalance(bid_quantities: Iterable[float | None],
               ask_quantities: Iterable[float | None]) -> float | None:
    bid = tuple(_quantity(value) for value in bid_quantities)
    ask = tuple(_quantity(value) for value in ask_quantities)
    if any(value is None for value in bid + ask):
        return None
    bid_total = fsum(value for value in bid if value is not None)
    ask_total = fsum(value for value in ask if value is not None)
    total = bid_total + ask_total
    if total <= 0:
        return None
    return (bid_total - ask_total) / total


def _features(row: GridExample) -> tuple[float | None, ...]:
    if len(row.bid_qty_by_level) < 5 or len(row.ask_qty_by_level) < 5:
        raise ValueError("D02 rows must provide five bid and ask depth levels")
    touch = _imbalance((row.touch_bid_qty,), (row.touch_ask_qty,))
    by_level = tuple(
        _imbalance(row.bid_qty_by_level[:level], row.ask_qty_by_level[:level])
        for level in DEPTH_LEVELS
    )
    return (touch, *by_level)


def _block_index(time_us: int) -> int:
    for index, (start, end) in enumerate(zip(BLOCK_EDGES_US, BLOCK_EDGES_US[1:])):
        if start <= time_us < end:
            return index
    raise ValueError(f"grid timestamp outside train interval: {time_us}")


def _label_state(row: GridExample, horizon_us: int, block_end_us: int) -> tuple[str, float | None]:
    label = row.labels.get(horizon_us)
    if label is None or label.source_time_us is None:
        return "missing", None
    if label.source_time_us < row.time_us:
        raise ValueError("forward label source time precedes its decision time")
    if label.source_time_us >= block_end_us:
        return "purged", None
    if label.move is None or not isfinite(float(label.move)):
        return "missing", None
    return "valid", float(label.move)


def _sign(value: float) -> int:
    return (value > 0) - (value < 0)


def _mean(values: list[float]) -> float | None:
    return fsum(values) / len(values) if values else None


def _correlation(xs: list[float], ys: list[float]) -> float | None:
    if len(xs) < 2:
        return None
    x_mean = fsum(xs) / len(xs)
    y_mean = fsum(ys) / len(ys)
    dx = [value - x_mean for value in xs]
    dy = [value - y_mean for value in ys]
    x_ss = fsum(value * value for value in dx)
    y_ss = fsum(value * value for value in dy)
    if x_ss <= 0 or y_ss <= 0:
        return None
    covariance = fsum(x * y for x, y in zip(dx, dy))
    return max(-1.0, min(1.0, covariance / sqrt(x_ss * y_ss)))


def _comparison_metrics(signals: list[float], moves: list[float]) -> dict[str, float | int | None]:
    signed_moves = [_sign(signal) * move for signal, move in zip(signals, moves)]
    return {
        "n": len(moves),
        "signed_mean_move": _mean(signed_moves),
        "pearson_r": _correlation(signals, moves),
    }


def _block_stat(values: list[float]) -> dict[str, float | int | None]:
    n = len(values)
    mean = _mean(values)
    if n < 2:
        return {"n_blocks": n, "mean": mean, "sd": None, "se": None}
    sd = sqrt(fsum((value - mean) ** 2 for value in values if mean is not None) / (n - 1))
    return {"n_blocks": n, "mean": mean, "sd": sd, "se": sd / sqrt(n)}


def analyze_grid(rows: Iterable[GridExample]) -> dict[str, object]:
    """Summarize touch versus top-k imbalance on paired, block-local examples.

    All 3 blocks, 3 horizons, and 5 depth levels are emitted, including empty
    groups. A label is purged when its actual source reaches that block's end.
    No sign threshold, fitting, selection, or trading metric is computed.
    """

    buckets: dict[tuple[int, int, int], dict[str, object]] = {}
    for block_index, (start, end) in enumerate(zip(BLOCK_EDGES_US, BLOCK_EDGES_US[1:]), 1):
        for horizon_us in HORIZONS_US:
            for level in DEPTH_LEVELS:
                buckets[(block_index, horizon_us, level)] = {
                    "block": block_index,
                    "block_start_us": start,
                    "block_end_us": end,
                    "horizon_us": horizon_us,
                    "depth_levels": level,
                    "n_grid": 0,
                    "n_touch_missing": 0,
                    "n_depth_missing": 0,
                    "n_label_missing": 0,
                    "n_label_purged": 0,
                    "touch_signals": [],
                    "depth_signals": [],
                    "moves": [],
                }

    previous_time: int | None = None
    for row in rows:
        if not TRAIN_START_US <= row.time_us < TRAIN_END_US:
            raise ValueError(f"grid timestamp outside permitted train interval: {row.time_us}")
        if previous_time is not None and row.time_us <= previous_time:
            raise ValueError("D02 grid rows must be strictly increasing by time")
        previous_time = row.time_us
        block_index = _block_index(row.time_us) + 1
        start = BLOCK_EDGES_US[block_index - 1]
        end = BLOCK_EDGES_US[block_index]
        features = _features(row)

        for horizon_us in HORIZONS_US:
            label_state, move = _label_state(row, horizon_us, end)
            for level in DEPTH_LEVELS:
                bucket = buckets[(block_index, horizon_us, level)]
                bucket["n_grid"] += 1  # type: ignore[operator]
                touch = features[0]
                depth = features[level]
                if touch is None:
                    bucket["n_touch_missing"] += 1  # type: ignore[operator]
                if depth is None:
                    bucket["n_depth_missing"] += 1  # type: ignore[operator]
                if label_state == "missing":
                    bucket["n_label_missing"] += 1  # type: ignore[operator]
                elif label_state == "purged":
                    bucket["n_label_purged"] += 1  # type: ignore[operator]
                if touch is None or depth is None or label_state != "valid":
                    continue
                bucket["touch_signals"].append(touch)  # type: ignore[union-attr]
                bucket["depth_signals"].append(depth)  # type: ignore[union-attr]
                bucket["moves"].append(move)  # type: ignore[union-attr]

    comparisons: list[dict[str, object]] = []
    paired_deltas: dict[tuple[int, int], list[float]] = {
        (horizon, level): [] for horizon in HORIZONS_US for level in DEPTH_LEVELS
    }
    for key in sorted(buckets):
        bucket = buckets[key]
        touch_signals = bucket.pop("touch_signals")
        depth_signals = bucket.pop("depth_signals")
        moves = bucket.pop("moves")
        touch_metrics = _comparison_metrics(touch_signals, moves)  # type: ignore[arg-type]
        depth_metrics = _comparison_metrics(depth_signals, moves)  # type: ignore[arg-type]
        signed_pair_deltas = [
            (_sign(depth) - _sign(touch)) * move
            for touch, depth, move in zip(touch_signals, depth_signals, moves)
        ]
        paired_delta = _mean(signed_pair_deltas)
        if paired_delta is not None:
            paired_deltas[(key[1], key[2])].append(paired_delta)
        comparisons.append({
            **bucket,
            "n_paired": len(moves),
            "touch": touch_metrics,
            "depth": depth_metrics,
            "paired_delta_signed_mean": paired_delta,
        })

    uncertainty = []
    for horizon_us in HORIZONS_US:
        for level in DEPTH_LEVELS:
            uncertainty.append({
                "horizon_us": horizon_us,
                "depth_levels": level,
                **_block_stat(paired_deltas[(horizon_us, level)]),
            })

    return {
        "schema_version": 1,
        "scope": {
            "train_interval_us": [TRAIN_START_US, TRAIN_END_US],
            "block_edges_us": list(BLOCK_EDGES_US),
            "horizons_us": list(HORIZONS_US),
            "depth_levels": list(DEPTH_LEVELS),
            "paired_support": "each level compares touch and top-k on the same valid row-label pairs",
            "label_purge": "actual label source_time_us >= the containing block end",
        },
        "comparisons": comparisons,
        "block_uncertainty": uncertainty,
    }
