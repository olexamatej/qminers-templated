"""Adapt the immutable D02 TRAIN grid and run the predeclared D06 diagnostic."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import platform
from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import TextIO

from analysis import FEATURE_FIELDS, HORIZONS_US, analyze_grid


EXPECTED_GRID_SHA256 = "6dfc53fa56157fb018ef159d8d834c8d484f4e356e90543e4d7668919b0df81b"
EXPECTED_GRID_ROWS = 71_999
DATASET_HASH = "362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940"

D02_GRID_COLUMNS = (
    "timestamp_us",
    "source_timestamp_us",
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
    "ofi_cumulative",
    "signed_volume_cumulative",
    "bid_missing",
    "ask_missing",
    "ofi_valid_transitions",
)

D02_FEATURE_COLUMNS = {
    "mid": "mid",
    "bid": "bid",
    "ask": "ask",
    "bid_qty": "bid_qty",
    "ask_qty": "ask_qty",
    "bid_depth_1": "bid_depth_1",
    "bid_depth_2": "bid_depth_2",
    "bid_depth_3": "bid_depth_3",
    "bid_depth_4": "bid_depth_4",
    "bid_depth_5": "bid_depth_5",
    "ask_depth_1": "ask_depth_1",
    "ask_depth_2": "ask_depth_2",
    "ask_depth_3": "ask_depth_3",
    "ask_depth_4": "ask_depth_4",
    "ask_depth_5": "ask_depth_5",
    "event_ofi_cum": "ofi_cumulative",
    "market_signed_trade_volume_cum": "signed_volume_cumulative",
}


def sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _integer(value: str | None, field: str) -> int:
    if value is None or not value.strip():
        raise ValueError(f"{field} must be a non-empty integer")
    try:
        return int(value)
    except ValueError as error:
        raise ValueError(f"{field} must be a non-empty integer") from error


def _number_or_missing(value: str | None, field: str) -> float | None:
    if value is None or not value.strip():
        return None
    try:
        parsed = float(value)
    except ValueError as error:
        raise ValueError(f"{field} must be numeric or an empty cell") from error
    if not math.isfinite(parsed):
        raise ValueError(f"{field} must be finite or an empty cell")
    return parsed


def _missing_flag(value: str | None, field: str) -> bool:
    if value == "0":
        return False
    if value == "1":
        return True
    raise ValueError(f"{field} must be encoded as 0 or 1")


def adapt_d02_grid_row(raw: Mapping[str, str | None]) -> dict[str, object]:
    """Project one serialized D02 row into analysis.analyze_grid's schema."""
    missing_columns = set(D02_GRID_COLUMNS) - set(raw)
    if missing_columns:
        raise ValueError(f"D02 row missing columns: {sorted(missing_columns)}")
    if any(raw[column] is None for column in D02_GRID_COLUMNS):
        raise ValueError("D02 row has fewer cells than the declared schema")

    row: dict[str, object] = {
        "grid_time_us": _integer(raw["timestamp_us"], "timestamp_us"),
        "source_time_us": _integer(raw["source_timestamp_us"], "source_timestamp_us"),
    }
    for analysis_field in FEATURE_FIELDS:
        row[analysis_field] = _number_or_missing(
            raw[D02_FEATURE_COLUMNS[analysis_field]], D02_FEATURE_COLUMNS[analysis_field]
        )

    bid_missing = _missing_flag(raw["bid_missing"], "bid_missing")
    ask_missing = _missing_flag(raw["ask_missing"], "ask_missing")
    if bid_missing != (row["bid"] is None):
        raise ValueError("bid_missing flag disagrees with the bid cell")
    if ask_missing != (row["ask"] is None):
        raise ValueError("ask_missing flag disagrees with the ask cell")

    row["missingness"] = {
        field: row[field] is None for field in FEATURE_FIELDS
    }
    return row


def iter_d02_grid_rows(source: TextIO) -> Iterable[dict[str, object]]:
    reader = csv.DictReader(source)
    if tuple(reader.fieldnames or ()) != D02_GRID_COLUMNS:
        raise ValueError("D02 grid columns differ from the declared immutable schema")
    for raw in reader:
        if None in raw:
            raise ValueError("D02 grid row has more cells than the declared schema")
        yield adapt_d02_grid_row(raw)


def _compact_result(result: Mapping[str, object]) -> dict[str, object]:
    """Retain requested counts, missingness, return moments, ACF, and purge counts."""
    return {
        "grid_rows": result["grid_rows"],
        "missingness": result["missingness"],
        "returns": result["returns"],
        "blocks": result["blocks"],
    }


def run_measurement(
    input_path: str | Path,
    output_path: str | Path,
    *,
    source_commit: str,
    expected_sha256: str = EXPECTED_GRID_SHA256,
) -> dict[str, object]:
    actual_sha256 = sha256_file(input_path)
    if actual_sha256 != expected_sha256:
        raise ValueError(f"D02 grid SHA-256 mismatch: {actual_sha256}")

    with Path(input_path).open("r", newline="", encoding="utf-8") as source:
        rows = list(iter_d02_grid_rows(source))
    if len(rows) != EXPECTED_GRID_ROWS:
        raise ValueError(f"expected {EXPECTED_GRID_ROWS} D02 grid rows, got {len(rows)}")

    result = analyze_grid(rows, horizons_us=HORIZONS_US, max_acf_lag=10)
    measurement = {
        "schema_version": 1,
        "experiment_id": "r1-20261107-121500z-d06",
        "nodes": ["D06.measure"],
        "dataset_hash": DATASET_HASH,
        "input": {
            "path": str(Path(input_path).resolve()),
            "sha256": actual_sha256,
            "bytes": Path(input_path).stat().st_size,
            "owner": "D02",
            "interval_us": [8_661, 7_200_000_000],
            "grid_interval_us": 100_000,
            "grid_rows_expected": EXPECTED_GRID_ROWS,
        },
        "source": {
            "commit": source_commit,
            "python": platform.python_version(),
            "thread_environment": {
                name: os.environ.get(name)
                for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")
            },
            "measure_py_sha256": sha256_file(Path(__file__)),
            "analysis_py_sha256": sha256_file(Path(__file__).with_name("analysis.py")),
        },
        "settings": {
            "horizons_us": list(HORIZONS_US),
            "blocks": "three epoch-anchored 40-minute intervals; first clipped to train start",
            "acf_lags": 10,
            "acf_returns_overlap": True,
            "annualized": False,
            "trading_or_pnl": False,
        },
        "analysis": _compact_result(result),
    }
    Path(output_path).write_text(json.dumps(measurement, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return measurement


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--source-commit", required=True)
    args = parser.parse_args()
    result = run_measurement(args.input, args.output, source_commit=args.source_commit)
    analysis = result["analysis"]
    print(json.dumps({"output": str(args.output), "grid_rows": analysis["grid_rows"]}))


if __name__ == "__main__":
    main()
