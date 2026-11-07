"""Measure S13 momentum diagnostics on the immutable D02 TRAIN grid only."""

from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path

import pandas as pd

from analysis import analyze_momentum, project_d02_grid


DATASET = "362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940"
TRAIN_INTERVAL_US = [8_661, 7_200_000_000]
D02_GRID_SHA256 = "6dfc53fa56157fb018ef159d8d834c8d484f4e356e90543e4d7668919b0df81b"
D02_GRID_ROWS = 71_999
D02_ROOT = Path(
    "/home/dev/.t3/worktrees/qminers-templated/t3-b9b03309/logs/campaign/d02/train-v1"
)
EXPERIMENT_DIR = Path(__file__).resolve().parent


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    started = time.perf_counter()
    summary_path = D02_ROOT / "summary.json"
    grid_path = D02_ROOT / "grid_100ms.csv"
    output_path = EXPERIMENT_DIR / "train-analysis.json"

    producer = json.loads(summary_path.read_text(encoding="utf-8"))
    if producer["dataset"] != DATASET:
        raise ValueError("D02 summary dataset does not match the locked manifest")
    if producer["interval_us"] != TRAIN_INTERVAL_US:
        raise ValueError("D02 summary interval does not match locked TRAIN")
    if producer["grid_us"] != 100_000 or producer["grid_rows"] != D02_GRID_ROWS:
        raise ValueError("D02 summary grid resolution or row count changed")
    if producer["artifacts"]["grid_100ms.csv"]["sha256"] != D02_GRID_SHA256:
        raise ValueError("D02 summary grid hash does not match the allocated artifact")

    grid_sha_before = sha256_file(grid_path)
    if grid_sha_before != D02_GRID_SHA256:
        raise ValueError("D02 grid file hash does not match the allocated artifact")
    if grid_path.stat().st_size != producer["artifacts"]["grid_100ms.csv"]["bytes"]:
        raise ValueError("D02 grid byte count does not match its summary")

    header = pd.read_csv(grid_path, nrows=0).columns.tolist()
    if header != producer["schema"]["grid"]:
        raise ValueError("D02 grid header does not match the producer schema")

    raw_grid = pd.read_csv(grid_path)
    if len(raw_grid) != D02_GRID_ROWS:
        raise ValueError("D02 grid row count does not match the allocated artifact")
    projected = project_d02_grid(raw_grid)
    analysis = analyze_momentum(projected)
    grid_sha_after = sha256_file(grid_path)
    if grid_sha_after != grid_sha_before:
        raise ValueError("D02 grid changed while the analysis was running")

    receipt = {
        "schema_version": "s13.train-analysis.v1",
        "dataset": DATASET,
        "split": {"name": "train", "start_us": TRAIN_INTERVAL_US[0], "end_us": TRAIN_INTERVAL_US[1]},
        "input": {
            "producer": "D02 causal train grid",
            "grid_path": str(grid_path),
            "grid_sha256": grid_sha_before,
            "grid_rows": len(raw_grid),
            "summary_path": str(summary_path),
            "summary_sha256": sha256_file(summary_path),
            "producer_source_commit": producer["source_commit"],
            "excluded_economic_rows_parsed_by_D02": producer["receipt"]["excluded_economic_rows_parsed"],
        },
        "projection": {
            "mapping": {
                "timestamp_us": "time_us",
                "source_timestamp_us": "source_time_us",
                "mid": "mid",
                "bid": "bid",
                "ask": "ask",
            },
            "row_order_preserved": True,
            "fill_or_interpolation": "none",
            "bid_missing_count": int(raw_grid["bid_missing"].sum()),
            "ask_missing_count": int(raw_grid["ask_missing"].sum()),
            "mid_missing_count": int(raw_grid["mid"].isna().sum()),
            "first_time_us": int(raw_grid["timestamp_us"].iloc[0]),
            "last_time_us": int(raw_grid["timestamp_us"].iloc[-1]),
            "max_source_time_us": int(raw_grid["source_timestamp_us"].max()),
        },
        "consumer": {
            "source": "experiments/r1-20261107-121500z-s13/analysis.py",
            "source_sha256": sha256_file(EXPERIMENT_DIR / "analysis.py"),
            "momentum": "mid(t) - mid(t - 1s)",
            "target": "mid(t + horizon) - mid(t)",
            "horizons_us": {"100ms": 100_000, "1s": 1_000_000, "5s": 5_000_000},
            "blocks_us": [[0, 2_400_000_000], [2_400_000_000, 4_800_000_000], [4_800_000_000, 7_200_000_000]],
            "spread_groups": ["spread_1", "spread_2", "spread_3plus"],
            "uncertainty": "delete-one non-overlapping 60s temporal-block jackknife standard error",
        },
        "runtime_seconds": time.perf_counter() - started,
        "economic_suffix_read_by_this_consumer": False,
        "analysis": analysis,
    }
    output_path.write_text(
        json.dumps(receipt, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {
                "output": str(output_path),
                "grid_sha256": grid_sha_before,
                "grid_rows": len(raw_grid),
                "runtime_seconds": receipt["runtime_seconds"],
                "blocks": len(analysis["blocks"]),
                "group_horizon_rows": sum(
                    len(block["groups"]) for block in analysis["blocks"]
                ),
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
