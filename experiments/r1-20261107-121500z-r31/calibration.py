"""Reconstruct T21 refresh opportunities from its TRAIN book-delta artifact."""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import heapq
import json
import struct
from pathlib import Path
from typing import Any


DATASET_ID = "362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940"
TRAIN_START_US = 8_661
TRAIN_END_US = 7_200_000_000
EXPECTED_EVENTS_SHA256 = "993464fa3d582e974cd194db91840723c2b724a67a3d05f2abac6ef0000416ec"
EXPECTED_EVENT_COUNT = 2_646_627
EXPECTED_T21_RUN_ID = "20261107T125520781258Z-7582baa6c91c"
EXPECTED_T21_SOURCE_COMMIT = "79a77772e9f82cce51234c7366e5d0d755691d34"
EXPECTED_T21_STRATEGY_SHA256 = "8e922472fe2321b30efcac673d1e51536cdccb2a3222dba2405d596dfae6021a"
PUBLIC_DEPTH = 20
REFRESH_US = 100_000
QUOTE_OFFSET = 0


class CalibrationError(RuntimeError):
    """Raised when an input artifact violates the frozen extraction contract."""


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(1 << 20):
            digest.update(chunk)
    return digest.hexdigest()


class AggregateBook:
    """Owner-separated quantities with lazy best-price heaps for visible touches."""

    def __init__(self) -> None:
        self.market: dict[str, dict[int, int]] = {"B": {}, "A": {}}
        self.user: dict[str, dict[int, int]] = {"B": {}, "A": {}}
        self.total: dict[str, dict[int, int]] = {"B": {}, "A": {}}
        self.market_heaps: dict[str, list[int]] = {"B": [], "A": []}
        self.total_heaps: dict[str, list[int]] = {"B": [], "A": []}

    @staticmethod
    def heap_price(side: str, price: int) -> int:
        return -price if side == "B" else price

    @staticmethod
    def unheap_price(side: str, value: int) -> int:
        return -value if side == "B" else value

    def apply(self, side: str, price: int, owner: str, qty_diff: int) -> None:
        owners = self.market if owner == "market" else self.user
        owner_levels = owners[side]
        old_owner_qty = owner_levels.get(price, 0)
        new_owner_qty = old_owner_qty + qty_diff
        if new_owner_qty < 0:
            raise CalibrationError(
                f"negative {owner} quantity: side={side} price={price} "
                f"old={old_owner_qty} diff={qty_diff}"
            )

        total_levels = self.total[side]
        old_total_qty = total_levels.get(price, 0)
        new_total_qty = old_total_qty + qty_diff
        if new_total_qty < 0:
            raise CalibrationError(
                f"negative aggregate quantity: side={side} price={price} "
                f"old={old_total_qty} diff={qty_diff}"
            )

        if new_owner_qty:
            owner_levels[price] = new_owner_qty
        else:
            owner_levels.pop(price, None)
        if new_total_qty:
            total_levels[price] = new_total_qty
        else:
            total_levels.pop(price, None)

        if owner == "market" and old_owner_qty == 0 and new_owner_qty > 0:
            heapq.heappush(self.market_heaps[side], self.heap_price(side, price))
        if old_total_qty == 0 and new_total_qty > 0:
            heapq.heappush(self.total_heaps[side], self.heap_price(side, price))

    def best_price(self, side: str, market_only: bool) -> int | None:
        levels = self.market[side] if market_only else self.total[side]
        heaps = self.market_heaps[side] if market_only else self.total_heaps[side]
        while heaps:
            price = self.unheap_price(side, heaps[0])
            if levels.get(price, 0) > 0:
                return price
            heapq.heappop(heaps)
        return None

    def market_touch(self, side: str) -> tuple[int | None, int]:
        full_best = self.best_price(side, market_only=False)
        market_best = self.best_price(side, market_only=True)
        if full_best is None or market_best is None:
            return None, 0
        distance = full_best - market_best if side == "B" else market_best - full_best
        if distance < 0:
            raise CalibrationError(f"market best lies outside full-book best: {side}")
        if distance >= PUBLIC_DEPTH:
            return None, 0
        return market_best, self.market[side][market_best]


def read_delta(row: dict[str, str], row_number: int) -> tuple[int, str, int, str, int]:
    try:
        timestamp = int(row["timestamp_us"])
        side = row["side"]
        price = int(row["price"])
        owner = row["owner"]
        qty_diff = int(row["qty_diff"])
    except (KeyError, TypeError, ValueError) as exc:
        raise CalibrationError(f"invalid book delta at row {row_number}: {exc}") from exc
    if side not in ("B", "A") or owner not in ("market", "user"):
        raise CalibrationError(
            f"unexpected book delta side/owner at row {row_number}: {side}/{owner}"
        )
    if not TRAIN_START_US <= timestamp < TRAIN_END_US:
        raise CalibrationError(f"book delta outside TRAIN at row {row_number}: {timestamp}")
    if price <= 0 or qty_diff == 0:
        raise CalibrationError(f"invalid price/quantity delta at row {row_number}")
    return timestamp, side, price, owner, qty_diff


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--t21-run", type=Path, required=True)
    parser.add_argument("--d02-events", type=Path, required=True)
    parser.add_argument(
        "--output-prefix",
        type=Path,
        default=Path("experiments/r1-20261107-121500z-r31/calibration"),
    )
    args = parser.parse_args()

    run_dir = args.t21_run.resolve()
    d02_events = args.d02_events.resolve()
    request_path = run_dir / "request.json"
    outcome_path = run_dir / "outcome.json"
    request: dict[str, Any] = json.loads(request_path.read_text())
    outcome: dict[str, Any] = json.loads(outcome_path.read_text())
    strategy_path = run_dir / "source/experiments/r1-20261107-121500z-t21/strategy.py"
    delta_path = Path(outcome["execution_config"]["book_delta_log_path"])

    if run_dir.name != EXPECTED_T21_RUN_ID:
        raise CalibrationError(f"unexpected T21 run id: {run_dir.name}")
    if request["id"] != EXPECTED_T21_RUN_ID or request["git"]["head"] != EXPECTED_T21_SOURCE_COMMIT:
        raise CalibrationError("T21 request id/source commit mismatch")
    if request["dataset"]["id"] != DATASET_ID:
        raise CalibrationError("T21 run used an unexpected dataset")
    if request["segment"] != {"name": "train", "start_us": TRAIN_START_US,
                              "end_us": TRAIN_END_US, "initial_exposure": "uninspected"}:
        raise CalibrationError("T21 run was not the frozen TRAIN interval")
    if request["candidate"]["candidate"] != "r1-20261107-121500z-t21-C001":
        raise CalibrationError("unexpected T21 candidate")
    params = request["candidate"]["params"]
    if params.get("refresh_us") != REFRESH_US or params.get("quote_offset") != QUOTE_OFFSET:
        raise CalibrationError("T21 refresh or quote-offset parameters changed")
    if outcome["status"] != "completed" or outcome["exit_code"] != 0:
        raise CalibrationError("T21 run did not complete successfully")
    if outcome["execution_config"]["public_depth"] != PUBLIC_DEPTH:
        raise CalibrationError("T21 public depth changed")
    if outcome["execution_config"]["order_accept_delay_ms"] != 5:
        raise CalibrationError("T21 order latency changed")

    strategy_hash = sha256_file(strategy_path)
    expected_strategy_hash = request["candidate"]["source_sha256"][
        "experiments/r1-20261107-121500z-t21/strategy.py"
    ]
    if strategy_hash != EXPECTED_T21_STRATEGY_SHA256 or strategy_hash != expected_strategy_hash:
        raise CalibrationError("T21 strategy snapshot hash mismatch")

    events_hash = sha256_file(d02_events)
    if events_hash != EXPECTED_EVENTS_SHA256:
        raise CalibrationError(f"D02 TRAIN event artifact hash mismatch: {events_hash}")
    delta_hash = sha256_file(delta_path)
    expected_delta_hash = outcome["output_sha256"]["book_deltas.csv"]
    if delta_hash != expected_delta_hash:
        raise CalibrationError(f"T21 book-delta artifact hash mismatch: {delta_hash}")

    counts = {
        "callback_count": 0,
        "refresh_count": 0,
        "opportunity_count": {"buy": 0, "sell": 0},
        "eligible_count": {"buy": 0, "sell": 0},
        "missing_touch_count": {"buy": 0, "sell": 0},
        "delta_rows_applied_at_callbacks": 0,
    }
    timestamp_digest = hashlib.sha256()
    book = AggregateBook()
    last_callback_us: int | None = None
    last_delta_us: int | None = None
    next_refresh_us = 0

    with delta_path.open("r", newline="") as delta_file:
        delta_reader = csv.DictReader(delta_file)
        expected_fields = ["timestamp_us", "side", "price", "owner", "qty_diff"]
        if delta_reader.fieldnames != expected_fields:
            raise CalibrationError(f"unexpected book-delta columns: {delta_reader.fieldnames}")
        delta_row_number = 1
        next_delta = None

        def read_next_delta() -> tuple[int, str, int, str, int] | None:
            nonlocal delta_row_number, last_delta_us
            row = next(delta_reader, None)
            if row is None:
                return None
            delta_row_number += 1
            record = read_delta(row, delta_row_number)
            timestamp = record[0]
            if last_delta_us is not None and timestamp < last_delta_us:
                raise CalibrationError(
                    f"book delta timestamps are out of row order at row {delta_row_number}"
                )
            last_delta_us = timestamp
            return record

        next_delta = read_next_delta()
        with gzip.open(d02_events, "rt", newline="") as event_file:
            event_reader = csv.DictReader(event_file)
            if not event_reader.fieldnames or "timestamp_us" not in event_reader.fieldnames:
                raise CalibrationError("D02 event file lacks timestamp_us")
            for event_row_number, event in enumerate(event_reader, start=2):
                try:
                    now_us = int(event["timestamp_us"])
                except (KeyError, TypeError, ValueError) as exc:
                    raise CalibrationError(
                        f"invalid D02 callback timestamp at row {event_row_number}"
                    ) from exc
                if not TRAIN_START_US <= now_us < TRAIN_END_US:
                    raise CalibrationError(f"D02 callback outside TRAIN: {now_us}")
                if last_callback_us is not None and now_us <= last_callback_us:
                    raise CalibrationError(
                        f"D02 callback timestamps are not strictly increasing at row "
                        f"{event_row_number}; input row order was preserved"
                    )
                last_callback_us = now_us
                counts["callback_count"] += 1
                timestamp_digest.update(struct.pack(">Q", now_us))

                while next_delta is not None and next_delta[0] <= now_us:
                    book.apply(next_delta[1], next_delta[2], next_delta[3], next_delta[4])
                    counts["delta_rows_applied_at_callbacks"] += 1
                    next_delta = read_next_delta()

                refresh = now_us >= next_refresh_us
                if not refresh:
                    continue
                next_refresh_us = now_us + REFRESH_US
                counts["refresh_count"] += 1

                bid, bid_qty = book.market_touch("B")
                ask, ask_qty = book.market_touch("A")
                bid_valid = bid is not None and bid - QUOTE_OFFSET > 0
                ask_valid = ask is not None and ask + QUOTE_OFFSET > 0
                if bid_valid:
                    counts["opportunity_count"]["buy"] += 1
                else:
                    counts["missing_touch_count"]["buy"] += 1
                if ask_valid:
                    counts["opportunity_count"]["sell"] += 1
                else:
                    counts["missing_touch_count"]["sell"] += 1

                if bid_valid and ask_valid and bid_qty > 0 and ask_qty > 0:
                    if bid_qty >= ask_qty:
                        counts["eligible_count"]["buy"] += 1
                    if bid_qty <= ask_qty:
                        counts["eligible_count"]["sell"] += 1

    if counts["callback_count"] != EXPECTED_EVENT_COUNT:
        raise CalibrationError(f"unexpected callback/event count: {counts['callback_count']}")
    if counts["callback_count"] != outcome["measured_events"]:
        raise CalibrationError("D02 callback count differs from T21 measured event count")
    if last_callback_us != outcome["last_market_event_us"]:
        raise CalibrationError("D02 final callback timestamp differs from T21 run")
    for side in ("buy", "sell"):
        if counts["opportunity_count"][side] + counts["missing_touch_count"][side] != counts["refresh_count"]:
            raise CalibrationError(f"opportunity/missing boundary failed for {side}")
        if counts["eligible_count"][side] > counts["opportunity_count"][side]:
            raise CalibrationError(f"eligible count exceeds opportunities for {side}")
        if counts["opportunity_count"][side] == 0:
            raise CalibrationError(f"missing calibration denominator for {side}")

    probabilities = {
        side: counts["eligible_count"][side] / counts["opportunity_count"][side]
        for side in ("buy", "sell")
    }
    csv_rows = [
        "side,refresh_count,opportunity_count,eligible_count,missing_touch_count,probability\n"
    ]
    for side in ("buy", "sell"):
        csv_rows.append(
            f"{side},{counts['refresh_count']},{counts['opportunity_count'][side]},"
            f"{counts['eligible_count'][side]},{counts['missing_touch_count'][side]},"
            f"{probabilities[side]:.17g}\n"
        )
    csv_bytes = "".join(csv_rows).encode("utf-8")
    csv_hash = hashlib.sha256(csv_bytes).hexdigest()
    args.output_prefix.parent.mkdir(parents=True, exist_ok=True)
    csv_path = args.output_prefix.with_suffix(".csv")
    csv_path.write_bytes(csv_bytes)

    strategy_source_hashes = request["candidate"]["source_sha256"]
    payload = {
        "schema_version": 1,
        "method": "stream T21 book deltas in artifact row order through each D02 callback timestamp",
        "dataset_id": DATASET_ID,
        "interval_us": {"start_inclusive": TRAIN_START_US, "end_exclusive": TRAIN_END_US},
        "refresh_rule": "first callback, then now_us >= previous_refresh_us + 100000; next = now_us + 100000",
        "book_rule": {
            "owners_tracked_separately": ["market", "user"],
            "public_window": "distance < 20 ticks from full market+user best on each side",
            "touch": "best visible market-only price; aggregate market quantity at that price",
            "opportunity": "valid positive side target before live-order/capacity checks",
            "eligible": "both market touches valid; buy iff bid_qty >= ask_qty; sell iff bid_qty <= ask_qty",
        },
        "counts": counts,
        "probability": probabilities,
        "probability_decimal": {side: f"{probabilities[side]:.17g}" for side in probabilities},
        "callback_timestamps_sha256_be_u64": timestamp_digest.hexdigest(),
        "inputs": {
            "d02_events_gzip": str(d02_events),
            "d02_events_gzip_sha256": events_hash,
            "t21_book_deltas": str(delta_path),
            "t21_book_deltas_sha256": delta_hash,
            "t21_run_id": EXPECTED_T21_RUN_ID,
            "t21_request_sha256": sha256_file(request_path),
            "t21_outcome_sha256": sha256_file(outcome_path),
        },
        "source": {
            "t21_source_commit": EXPECTED_T21_SOURCE_COMMIT,
            "t21_strategy_snapshot_sha256": strategy_hash,
            "t21_engine_snapshot_sha256": strategy_source_hashes["simulator/simulator.py"],
            "t21_strategy_path": str(strategy_path),
        },
        "output": {
            "csv_path": str(csv_path),
            "csv_sha256": csv_hash,
            "script_sha256": sha256_file(Path(__file__).resolve()),
        },
        "boundary_assertions": {
            "input_event_hash_matches_d02_manifest": True,
            "t21_book_delta_hash_matches_outcome": True,
            "callback_rows_match_t21_measured_events": True,
            "timestamps_in_row_order_and_unique": True,
            "all_applied_deltas_within_train": True,
            "nonnegative_market_user_and_total_quantities": True,
            "all_callbacks_in_train": True,
            "last_callback_matches_t21_last_market_event": True,
            "opportunity_plus_missing_equals_refresh_for_both_sides": True,
            "nonzero_denominators": True,
        },
    }
    json_path = args.output_prefix.with_suffix(".json")
    json_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"result": "calibrated", "probability": probabilities,
                      "counts": counts, "outputs": [str(csv_path), str(json_path)]},
                     sort_keys=True))


if __name__ == "__main__":
    main()
