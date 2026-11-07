"""One-pass adapter from the immutable D02 TRAIN event artifact to D03 timing."""

from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import platform
import shlex
import sys
import time

from analysis import event_timing_diagnostics, hypothetical_callback_delay_summary


EXPERIMENT_ID = "r1-20261107-121500z-d03"
DATASET_ID = "362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940"
TRAIN_START_US = 8_661
TRAIN_END_US = 7_200_000_000
EXPECTED_EVENT_COUNT = 2_646_627
EXPECTED_INPUT_SHA256 = "993464fa3d582e974cd194db91840723c2b724a67a3d05f2abac6ef0000416ec"
EXPECTED_INPUT_BYTES = 69_229_302
LATENCY_US = 5_000
D02_EVENTS_PATH = Path(
    "/home/dev/.t3/worktrees/qminers-templated/t3-b9b03309/logs/campaign/d02/train-v1/events.csv.gz"
)
RESULT_PATH = Path(__file__).with_name("results.measure.json")

EVENT_COLUMNS = (
    "sequence",
    "timestamp_us",
    "operation",
    "order_id",
    "side",
    "volume",
    "price",
    "lifespan",
    "removed_side",
    "removed_price",
    "removed_quantity",
    "created_timestamp_us",
    "cancel_age_us",
    "matched_quantity",
    "match_count",
    "signed_volume",
    "ioc_discarded",
    "insert_resting_quantity",
    "mid_before",
    "mid",
    "bid",
    "ask",
    "bid_qty",
    "ask_qty",
    "bid_total_qty",
    "ask_total_qty",
    "bid_public_qty",
    "ask_public_qty",
    "ofi_cumulative",
    "signed_volume_cumulative",
)


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_train_event_timestamps(
    compressed_payload: bytes,
    *,
    expected_sha256: str = EXPECTED_INPUT_SHA256,
    start_us: int = TRAIN_START_US,
    end_us: int = TRAIN_END_US,
    expected_event_count: int | None = EXPECTED_EVENT_COUNT,
) -> list[int]:
    """Verify a D02 events gzip and extract every raw timestamp in row order."""
    actual_sha256 = _sha256(compressed_payload)
    if actual_sha256 != expected_sha256:
        raise ValueError(
            f"D02 events SHA-256 mismatch: expected {expected_sha256}, got {actual_sha256}"
        )

    timestamps: list[int] = []
    previous_timestamp: int | None = None
    with gzip.GzipFile(fileobj=io.BytesIO(compressed_payload), mode="rb") as compressed:
        with io.TextIOWrapper(compressed, encoding="utf-8", newline="") as text:
            reader = csv.DictReader(text)
            if reader.fieldnames != list(EVENT_COLUMNS):
                raise ValueError(
                    "D02 event schema mismatch: expected exact ordered columns "
                    f"{list(EVENT_COLUMNS)!r}, got {reader.fieldnames!r}"
                )

            for line_number, row in enumerate(reader, start=2):
                if None in row or any(value is None for value in row.values()):
                    raise ValueError(f"malformed D02 CSV row at line {line_number}")
                raw_timestamp = row["timestamp_us"]
                if not raw_timestamp.isascii() or not raw_timestamp.isdigit():
                    raise ValueError(
                        f"invalid timestamp_us at D02 CSV line {line_number}: {raw_timestamp!r}"
                    )
                timestamp_us = int(raw_timestamp)
                if not start_us <= timestamp_us < end_us:
                    raise ValueError(
                        f"timestamp outside TRAIN [{start_us},{end_us}) at line {line_number}"
                    )
                if (
                    previous_timestamp is not None
                    and timestamp_us < previous_timestamp
                ):
                    raise ValueError(
                        f"timestamp order decreases at D02 CSV line {line_number}"
                    )
                timestamps.append(timestamp_us)
                previous_timestamp = timestamp_us

    if expected_event_count is not None and len(timestamps) != expected_event_count:
        raise ValueError(
            f"D02 TRAIN event count mismatch: expected {expected_event_count}, "
            f"got {len(timestamps)}"
        )
    return timestamps


def _compact_event_timing(diagnostics: dict[str, object]) -> dict[str, object]:
    """Keep every one-second count while encoding its fixed bins as a vector."""
    intensity = diagnostics["intensity_1s"]
    bins = intensity["bins"]
    return {
        "event_count": diagnostics["event_count"],
        "interarrival_us": diagnostics["interarrival_us"],
        "intensity_1s": {
            "window_us": intensity["window_us"],
            "anchor_us": intensity["anchor_us"],
            "event_count": intensity["event_count"],
            "max_events_per_second": intensity["max_events_per_second"],
            "event_count_by_bin": [row["event_count"] for row in bins],
        },
        "sub_latency_bursts": diagnostics["sub_latency_bursts"],
        "long_gaps": diagnostics["long_gaps"],
    }


def _source_hashes() -> dict[str, str]:
    own_dir = Path(__file__).resolve().parent
    return {
        "experiments/r1-20261107-121500z-d03/measure.py": _sha256(
            (own_dir / "measure.py").read_bytes()
        ),
        "experiments/r1-20261107-121500z-d03/analysis.py": _sha256(
            (own_dir / "analysis.py").read_bytes()
        ),
        "experiments/r1-20261107-121500z-d03/ARTIFACT_SCHEMA.md": _sha256(
            (own_dir / "ARTIFACT_SCHEMA.md").read_bytes()
        ),
    }


def run_measurement(source_commit: str) -> dict[str, object]:
    started = time.perf_counter()
    compressed_payload = D02_EVENTS_PATH.read_bytes()
    input_sha256 = _sha256(compressed_payload)
    if len(compressed_payload) != EXPECTED_INPUT_BYTES:
        raise ValueError(
            f"D02 events byte count mismatch: expected {EXPECTED_INPUT_BYTES}, "
            f"got {len(compressed_payload)}"
        )
    timestamps = read_train_event_timestamps(compressed_payload)
    del compressed_payload

    event_count = len(timestamps)
    first_timestamp_us = timestamps[0] if timestamps else None
    last_timestamp_us = timestamps[-1] if timestamps else None
    diagnostics = _compact_event_timing(event_timing_diagnostics(timestamps))
    callback_delays = hypothetical_callback_delay_summary(
        timestamps, latency_us=LATENCY_US
    )
    del timestamps

    return {
        "schema": "d03-timing-measure-v1",
        "experiment_id": EXPERIMENT_ID,
        "provenance": {
            "source_commit": source_commit,
            "source_sha256": _source_hashes(),
            "command_argv": [sys.executable, *sys.argv],
            "measured_at_utc": datetime.now(timezone.utc).isoformat(),
            "input": {
                "dataset": DATASET_ID,
                "artifact_path": str(D02_EVENTS_PATH),
                "artifact_sha256": input_sha256,
                "artifact_bytes": EXPECTED_INPUT_BYTES,
                "schema_columns": list(EVENT_COLUMNS),
                "interval_us": {
                    "start_inclusive": TRAIN_START_US,
                    "end_exclusive": TRAIN_END_US,
                },
                "events_read": event_count,
                "first_timestamp_us": first_timestamp_us,
                "last_timestamp_us": last_timestamp_us,
                "missing_timestamp_count": 0,
                "row_order_preserved": True,
                "single_disk_read": True,
            },
            "engine_contract": {
                "latency_us": LATENCY_US,
                "matching": "FIFO",
                "fees": 0,
                "public_depth_ticks": 20,
                "accounting": "flat-cold-start-market-history-eof-drain-v1",
                "thread_limits": {
                    name: os.environ.get(name)
                    for name in (
                        "OMP_NUM_THREADS",
                        "OPENBLAS_NUM_THREADS",
                        "MKL_NUM_THREADS",
                    )
                },
            },
            "environment": {
                "python": sys.version,
                "implementation": platform.python_implementation(),
                "platform": platform.platform(),
                "machine": platform.machine(),
                "executable": sys.executable,
            },
            "elapsed_seconds": round(time.perf_counter() - started, 6),
        },
        "event_timing": diagnostics,
        "activation_timing": {
            "empirical_private_action_log_available": False,
            "empirical_internal_activation_measurement": None,
            "theoretical_internal_ready_timestamp": {
                "formula": "submitted_us + 5000",
                "latency_us": LATENCY_US,
                "rule": "due when ready_at_us <= market_event_timestamp_us; processed before that row, with the callback after the row",
                "source_reference": {
                    "commit": "a2e80cb036ebbfe071a8400187680461ce1785f2",
                    "core_path": "experiments/r1-20261107-121500z-d08/order_core.py",
                    "core_sha256": "2a65166f0703b90020ad7c8f8e2b1c50159baf5b7f426c532357ff786878e735",
                    "fixture_path": "experiments/r1-20261107-121500z-d08/test_order_core.py",
                    "fixtures": [
                        "test_send_reserves_both_sides_before_accept_and_cancel_before_accept",
                        "test_cancel_due_at_market_timestamp_precedes_market_fill",
                    ],
                },
            },
            "derived_public_callback_wait": {
                "is_empirical_action_measurement": False,
                "definition": "For each TRAIN event row, assume a hypothetical submission at its timestamp; find the first TRAIN event timestamp >= submitted_us + 5000. The public callback follows that row.",
                "right_censoring": "No event at/after the ready timestamp before TRAIN end is right-censored; no post-TRAIN rows are read.",
                "summary": callback_delays,
            },
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-commit", required=True)
    args = parser.parse_args()
    if len(args.source_commit) != 40 or any(
        char not in "0123456789abcdef" for char in args.source_commit
    ):
        parser.error("--source-commit must be a full lowercase Git SHA-1")

    result = run_measurement(args.source_commit)
    RESULT_PATH.write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(
        f"wrote {RESULT_PATH} ({result['provenance']['input']['events_read']} TRAIN events)"
    )
    print(shlex.join([sys.executable, *sys.argv]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
