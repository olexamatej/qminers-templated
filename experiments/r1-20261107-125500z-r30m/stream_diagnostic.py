#!/usr/bin/env python3
"""Measure fill markouts from completed train replay ledgers and book deltas."""

from __future__ import annotations

import argparse
import csv
import hashlib
import heapq
import json
import math
from collections import defaultdict
from pathlib import Path
from typing import Iterable, TextIO


DATASET_ID = "362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940"
ACCOUNT_MODE = "flat-cold-start-market-history-eof-drain-v1"
TRAIN_START_US = 8_661
TRAIN_END_US = 7_200_000_000
BLOCKS = (
    (8_661, 2_400_000_000),
    (2_400_000_000, 4_800_000_000),
    (4_800_000_000, 7_200_000_000),
)
HORIZONS_US = (100_000, 1_000_000, 5_000_000)
CLUSTER_US = 60_000_000
RUN_IDS = (
    "20261107T123924222920Z-86e76db35419",
    "20261107T125519628183Z-ea8aed8cea8e",
    "20261107T125520781258Z-7582baa6c91c",
    "20261107T125627781749Z-74ceb63b207e",
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as stream:
        return json.load(stream)


def classify_target(target_us: int, block_start_us: int, block_end_us: int,
                    actual_end_us: int) -> str:
    """Return one disjoint disposition; block purge takes precedence."""
    if target_us < block_start_us:
        raise ValueError("target precedes its fill block")
    if target_us >= block_end_us:
        return "purged_block_end"
    if target_us > actual_end_us:
        return "censored_actual_end"
    return "eligible"


def signed_markout(side: str, fill_price: int, mid: float) -> float:
    if side not in ("B", "A"):
        raise ValueError(f"unexpected fill side: {side}")
    return (1.0 if side == "B" else -1.0) * (mid - fill_price)


def apply_timestamp_group(
    state: dict[tuple[str, int], int],
    bids: list[int],
    asks: list[int],
    deltas: dict[tuple[str, int], int],
) -> None:
    """Apply one timestamp's net market deltas, then enforce nonnegative L2."""
    for (side, price), qty_diff in deltas.items():
        key = (side, price)
        quantity = state.get(key, 0) + qty_diff
        if quantity < 0:
            raise ValueError(f"negative market quantity after timestamp group: {key}={quantity}")
        if quantity:
            state[key] = quantity
            if side == "B":
                heapq.heappush(bids, -price)
            else:
                heapq.heappush(asks, price)
        else:
            state.pop(key, None)


def best_price(state: dict[tuple[str, int], int], heap: list[int], side: str) -> int | None:
    while heap:
        raw_price = heap[0]
        price = -raw_price if side == "B" else raw_price
        if state.get((side, price), 0) > 0:
            return price
        heapq.heappop(heap)
    return None


def mid_from_state(state: dict[tuple[str, int], int], bids: list[int],
                   asks: list[int]) -> float | None:
    bid = best_price(state, bids, "B")
    ask = best_price(state, asks, "A")
    if bid is None or ask is None:
        return None
    return (bid + ask) / 2.0


def _parse_delta(row: dict[str, str]) -> tuple[int, str, int, str, int]:
    return (int(row["timestamp_us"]), row["side"], int(row["price"]),
            row["owner"], int(row["qty_diff"]))


def stream_asof_mids(
    delta_stream: TextIO,
    queries: list[tuple[int, tuple[int, int]]],
    actual_end_us: int,
) -> tuple[dict[tuple[int, int], float | None], dict[str, int]]:
    """Replay market deltas once and answer target queries after full timestamp ties."""
    reader = csv.DictReader(delta_stream)
    expected_fields = ["timestamp_us", "side", "price", "owner", "qty_diff"]
    if reader.fieldnames != expected_fields:
        raise ValueError(f"unexpected book delta columns: {reader.fieldnames}")

    ordered_queries = sorted(queries, key=lambda query: (query[0], query[1]))
    answers: dict[tuple[int, int], float | None] = {}
    state: dict[tuple[str, int], int] = {}
    bids: list[int] = []
    asks: list[int] = []
    query_index = 0
    last_timestamp = -1
    applied_groups = 0
    applied_rows = 0
    user_rows_ignored = 0
    first = next(reader, None)

    while first is not None:
        timestamp_us, side, price, owner, qty_diff = _parse_delta(first)
        if timestamp_us < last_timestamp:
            raise ValueError("book delta timestamps are not nondecreasing")
        if timestamp_us > actual_end_us:
            break
        if timestamp_us < TRAIN_START_US or timestamp_us >= TRAIN_END_US:
            raise ValueError(f"book delta outside permitted TRAIN interval: {timestamp_us}")

        while query_index < len(ordered_queries) and ordered_queries[query_index][0] < timestamp_us:
            target_us, key = ordered_queries[query_index]
            answers[key] = mid_from_state(state, bids, asks)
            query_index += 1

        timestamp_group: dict[tuple[str, int], int] = defaultdict(int)
        group_rows = 0
        row = first
        while row is not None:
            row_timestamp, row_side, row_price, owner, row_qty_diff = _parse_delta(row)
            if row_timestamp != timestamp_us:
                first = row
                break
            if row_side not in ("B", "A"):
                raise ValueError(f"unexpected delta side: {row_side}")
            if owner not in ("market", "user"):
                raise ValueError(f"unexpected book owner: {owner}")
            if owner == "market":
                timestamp_group[(row_side, row_price)] += row_qty_diff
            else:
                user_rows_ignored += 1
            group_rows += 1
            row = next(reader, None)
        else:
            first = None

        apply_timestamp_group(state, bids, asks, timestamp_group)
        applied_groups += 1
        applied_rows += group_rows
        last_timestamp = timestamp_us
        while query_index < len(ordered_queries) and ordered_queries[query_index][0] == timestamp_us:
            target_us, key = ordered_queries[query_index]
            answers[key] = mid_from_state(state, bids, asks)
            query_index += 1

    while query_index < len(ordered_queries):
        target_us, key = ordered_queries[query_index]
        if target_us > actual_end_us:
            raise ValueError("attempted to answer a markout after actual_end_us")
        answers[key] = mid_from_state(state, bids, asks)
        query_index += 1

    if len(answers) != len(queries):
        raise ValueError("one or more as-of queries were not answered")
    return answers, {
        "market_delta_rows_applied": applied_rows,
        "timestamp_groups_applied": applied_groups,
        "user_delta_rows_excluded": user_rows_ignored,
    }


def parse_and_reconcile_fills(path: Path, outcome: dict) -> list[dict]:
    fills: list[dict] = []
    cash = 0
    inventory = 0
    last_timestamp_us = -1
    with path.open(newline="", encoding="utf-8") as stream:
        reader = csv.DictReader(stream)
        expected_fields = ["timestamp_us", "order_id", "side", "price", "quantity", "cash", "inventory"]
        if reader.fieldnames != expected_fields:
            raise ValueError(f"unexpected fill columns: {reader.fieldnames}")
        for row_number, row in enumerate(reader, start=2):
            timestamp_us = int(row["timestamp_us"])
            side = row["side"]
            price = int(row["price"])
            quantity = int(row["quantity"])
            if timestamp_us < last_timestamp_us:
                raise ValueError("fill timestamps are not nondecreasing")
            if not TRAIN_START_US <= timestamp_us <= outcome["actual_end_us"]:
                raise ValueError(f"fill outside actual TRAIN replay: line {row_number}, ts={timestamp_us}")
            if side not in ("B", "A") or quantity <= 0:
                raise ValueError(f"invalid fill side/quantity at line {row_number}")
            sign = 1 if side == "B" else -1
            cash -= sign * quantity * price
            inventory += sign * quantity
            if cash != int(row["cash"]) or inventory != int(row["inventory"]):
                raise ValueError(f"fill cash/inventory identity failed at line {row_number}")
            fills.append({
                "timestamp_us": timestamp_us,
                "side": side,
                "price": price,
                "quantity": quantity,
            })
            last_timestamp_us = timestamp_us

    metrics = outcome["metrics"]
    if len(fills) != metrics["own_fill_events"]:
        raise ValueError("fill row count does not reconcile with outcome own_fill_events")
    if sum(fill["quantity"] for fill in fills) != metrics["traded_volume"]:
        raise ValueError("fill quantity does not reconcile with outcome traded_volume")
    if cash != metrics["cash"] or inventory != metrics["inventory"]:
        raise ValueError("fill ledger totals do not reconcile with outcome cash/inventory")
    return fills


def cluster_se(cluster_sums: dict[int, list[float]], mean: float,
               weight_index: int, value_index: int) -> float | None:
    clusters = len(cluster_sums)
    if clusters < 2:
        return None
    total_weight = sum(values[weight_index] for values in cluster_sums.values())
    if total_weight <= 0:
        return None
    influences = [values[value_index] - mean * values[weight_index]
                  for values in cluster_sums.values()]
    variance = clusters / (clusters - 1) * sum(value * value for value in influences)
    return math.sqrt(variance) / total_weight


def resolve_run(coordinator_root: Path, run_id: str) -> tuple[dict, dict, Path, Path, dict]:
    run_dir = coordinator_root / "experiments" / "runs" / run_id
    request_path = run_dir / "request.json"
    outcome_path = run_dir / "outcome.json"
    if not request_path.is_file() or not outcome_path.is_file():
        raise FileNotFoundError(f"missing immutable tracker record for {run_id}")
    request = read_json(request_path)
    outcome = read_json(outcome_path)
    if request.get("id") != run_id:
        raise ValueError(f"request ID mismatch for {run_id}")
    if request["dataset"]["id"] != DATASET_ID:
        raise ValueError(f"dataset mismatch for {run_id}")
    segment = request["segment"]
    if (segment.get("name") != "train" or segment.get("start_us") != TRAIN_START_US
            or segment.get("end_us") != TRAIN_END_US):
        raise ValueError(f"segment mismatch for {run_id}")
    if request["account_mode"] != ACCOUNT_MODE or request["final"] is not False:
        raise ValueError(f"account/final state mismatch for {run_id}")
    if outcome["status"] != "completed" or outcome["exit_code"] != 0:
        raise ValueError(f"run is not successfully completed: {run_id}")
    if outcome["measured_events"] != 2_646_627:
        raise ValueError(f"unexpected event count for {run_id}")
    actual_end_us = outcome["actual_end_us"]
    if not TRAIN_START_US <= actual_end_us < TRAIN_END_US:
        raise ValueError(f"actual end outside permitted TRAIN interval for {run_id}")

    expected_paths = {
        "fills.csv": coordinator_root / "logs" / "experiments" / run_id / "fills.csv",
        "book_deltas.csv": coordinator_root / "logs" / "experiments" / run_id / "book_deltas.csv",
    }
    for name, path in expected_paths.items():
        if not path.is_file():
            raise FileNotFoundError(path)
        recorded = outcome["output_sha256"][name]
        actual = sha256_file(path)
        if actual != recorded:
            raise ValueError(f"{name} SHA-256 differs from outcome for {run_id}")
        if name == "book_deltas.csv" and Path(outcome["execution_config"]["book_delta_log_path"]) != path:
            raise ValueError(f"book delta path differs from request/outcome for {run_id}")

    hashes = {
        "request_json": sha256_file(request_path),
        "outcome_json": sha256_file(outcome_path),
        "fills_csv": outcome["output_sha256"]["fills.csv"],
        "book_deltas_csv": outcome["output_sha256"]["book_deltas.csv"],
    }
    return request, outcome, expected_paths["fills.csv"], expected_paths["book_deltas.csv"], hashes


def measure_run(coordinator_root: Path, run_id: str) -> dict:
    request, outcome, fills_path, deltas_path, input_hashes = resolve_run(coordinator_root, run_id)
    fills = parse_and_reconcile_fills(fills_path, outcome)
    block_records: dict[tuple[int, int], dict] = {}
    queries: list[tuple[int, tuple[int, int]]] = []
    fill_count_by_block = [0, 0, 0]
    quantity_by_block = [0, 0, 0]

    for fill_index, fill in enumerate(fills):
        block_index = next((i for i, (start, end) in enumerate(BLOCKS)
                            if start <= fill["timestamp_us"] < end), None)
        if block_index is None:
            raise ValueError(f"fill does not belong to a fixed TRAIN block: {fill}")
        fill_count_by_block[block_index] += 1
        quantity_by_block[block_index] += fill["quantity"]
        block_start, block_end = BLOCKS[block_index]
        for horizon_us in HORIZONS_US:
            target_us = fill["timestamp_us"] + horizon_us
            key = (fill_index, horizon_us)
            stats = block_records.setdefault((block_index, horizon_us), {
                "fill_count": 0,
                "fill_quantity": 0,
                "eligible_count": 0,
                "eligible_quantity": 0,
                "purged_block_end_count": 0,
                "purged_block_end_quantity": 0,
                "censored_actual_end_count": 0,
                "censored_actual_end_quantity": 0,
                "missing_mid_count": 0,
                "missing_mid_quantity": 0,
                "sum_per_fill": 0.0,
                "sum_quantity_weighted": 0.0,
                "clusters": defaultdict(lambda: [0.0, 0.0, 0.0, 0.0]),
            })
            stats["fill_count"] += 1
            stats["fill_quantity"] += fill["quantity"]
            disposition = classify_target(target_us, block_start, block_end, outcome["actual_end_us"])
            if disposition != "eligible":
                stats[f"{disposition}_count"] += 1
                stats[f"{disposition}_quantity"] += fill["quantity"]
                continue
            stats["eligible_count"] += 1
            stats["eligible_quantity"] += fill["quantity"]
            queries.append((target_us, key))

    with deltas_path.open(newline="", encoding="utf-8") as stream:
        mids, delta_summary = stream_asof_mids(stream, queries, outcome["actual_end_us"])

    for fill_index, fill in enumerate(fills):
        block_index = next(i for i, (start, end) in enumerate(BLOCKS)
                           if start <= fill["timestamp_us"] < end)
        for horizon_us in HORIZONS_US:
            stats = block_records[(block_index, horizon_us)]
            target_us = fill["timestamp_us"] + horizon_us
            if classify_target(target_us, *BLOCKS[block_index], outcome["actual_end_us"]) != "eligible":
                continue
            mid = mids[(fill_index, horizon_us)]
            if mid is None:
                stats["missing_mid_count"] += 1
                stats["missing_mid_quantity"] += fill["quantity"]
                continue
            markout = signed_markout(fill["side"], fill["price"], mid)
            stats["sum_per_fill"] += markout
            stats["sum_quantity_weighted"] += fill["quantity"] * markout
            cluster = fill["timestamp_us"] // CLUSTER_US
            values = stats["clusters"][cluster]
            values[0] += 1
            values[1] += markout
            values[2] += fill["quantity"]
            values[3] += fill["quantity"] * markout

    result_blocks = []
    for (block_index, horizon_us), stats in sorted(block_records.items()):
        valid_count = stats["eligible_count"] - stats["missing_mid_count"]
        valid_quantity = stats["eligible_quantity"] - stats["missing_mid_quantity"]
        mean_per_fill = stats["sum_per_fill"] / valid_count if valid_count else None
        mean_per_lot = stats["sum_quantity_weighted"] / valid_quantity if valid_quantity else None
        clusters = stats.pop("clusters")
        per_fill_cluster_sums = {key: value for key, value in clusters.items()}
        per_lot_cluster_sums = {key: value for key, value in clusters.items()}
        result_blocks.append({
            "block": block_index + 1,
            "block_start_us": BLOCKS[block_index][0],
            "block_end_us": BLOCKS[block_index][1],
            "horizon_us": horizon_us,
            **stats,
            "valid_count": valid_count,
            "valid_quantity": valid_quantity,
            "cluster_count_60s": len(clusters),
            "mean_per_fill_ticks": mean_per_fill,
            "se_per_fill_ticks_60s_cluster": (
                cluster_se(per_fill_cluster_sums, mean_per_fill, 0, 1)
                if mean_per_fill is not None else None
            ),
            "mean_per_lot_ticks": mean_per_lot,
            "se_per_lot_ticks_60s_cluster": (
                cluster_se(per_lot_cluster_sums, mean_per_lot, 2, 3)
                if mean_per_lot is not None else None
            ),
        })

    metrics = outcome["metrics"]
    terminal_markout = metrics["terminal_markout"]
    if not math.isclose(metrics["cash"] + terminal_markout - metrics["breach_penalty"],
                        metrics["pnl"], abs_tol=1e-9, rel_tol=0):
        raise ValueError("terminal sweep, cash, penalty, and PnL do not reconcile")
    if not math.isclose(metrics["mark_price"] * metrics["inventory"],
                        terminal_markout, abs_tol=1e-9, rel_tol=0):
        raise ValueError("outcome terminal mark price/inventory do not match terminal sweep")

    candidate = request["candidate"]
    return {
        "run_id": run_id,
        "candidate_id": candidate["candidate"],
        "strategy": candidate["strategy"],
        "strategy_sha256": candidate.get("source_sha256", {}).get(candidate["strategy"]),
        "source_commit": request["git"]["head"],
        "source_branch": request["git"]["branch"],
        "bundle_sha256": request["bundle"],
        "dataset_id": request["dataset"]["id"],
        "segment": request["segment"],
        "account_mode": request["account_mode"],
        "actual_end_us": outcome["actual_end_us"],
        "measured_events": outcome["measured_events"],
        "input_hashes": input_hashes,
        "fill_ledger": {
            "rows": len(fills),
            "quantity": sum(fill["quantity"] for fill in fills),
            "cash": metrics["cash"],
            "inventory": metrics["inventory"],
            "block_fill_rows": fill_count_by_block,
            "block_quantity": quantity_by_block,
            "identity": "row-by-row cash -= sign*quantity*price; inventory += sign*quantity",
        },
        "terminal_account": {
            "cash": metrics["cash"],
            "inventory": metrics["inventory"],
            "terminal_sweep_markout": terminal_markout,
            "breach_penalty": metrics["breach_penalty"],
            "pnl": metrics["pnl"],
            "consistency": "cash + terminal_sweep_markout - breach_penalty == pnl; mark_price*inventory == terminal_sweep_markout",
        },
        "delta_reconstruction": delta_summary,
        "blocks": result_blocks,
        "notes": [
            "Mid uses the best market-owned bid and ask after all deltas at or before target_us; owner=user deltas are excluded.",
            "Each timestamp group is net-applied before querying; market quantities must remain nonnegative after the group.",
            "Block-end purges take precedence; actual-end censor counts only in-block targets after actual_end_us.",
            "A missing mid means either market-owned side is empty at the target.",
            "The replay book contains this candidate's execution impact; no D02 baseline mid or original tape was read.",
            "The terminal sweep is the immutable outcome metric, not a midpoint estimate.",
        ],
    }


def synthetic_boundary_check() -> None:
    if classify_target(99, 0, 100, 95) != "censored_actual_end":
        raise AssertionError("in-block target past actual_end must be censored")
    if classify_target(95, 0, 100, 95) != "eligible":
        raise AssertionError("target at actual_end must be eligible")
    if classify_target(100, 0, 100, 95) != "purged_block_end":
        raise AssertionError("target at block end must be purged")

    rows = [
        (8_661, "B", 99, "market", 2), (8_661, "A", 101, "market", 2),
        (8_671, "A", 101, "market", -1), (8_671, "A", 102, "market", 1),
        (8_671, "B", 99, "market", -1), (8_671, "B", 98, "market", 1),
        (8_681, "A", 101, "market", -1), (8_681, "A", 102, "market", -1),
        (8_681, "A", 104, "market", 1),
    ]
    import io

    stream = io.StringIO("timestamp_us,side,price,owner,qty_diff\n" + "".join(
        f"{ts},{side},{price},{owner},{qty}\n" for ts, side, price, owner, qty in rows
    ))
    queries = [(8_670, (0, 0)), (8_671, (0, 1)), (8_680, (0, 2)), (8_681, (0, 3))]
    mids, _ = stream_asof_mids(stream, queries, actual_end_us=8_681)
    expected = {(0, 0): 100.0, (0, 1): 100.0, (0, 2): 100.0, (0, 3): 101.5}
    if mids != expected:
        raise AssertionError(f"as-of tie/future boundary mismatch: {mids}")
    if signed_markout("B", 100, 101.0) != 1.0 or signed_markout("A", 100, 101.0) != -1.0:
        raise AssertionError("signed markout orientation mismatch")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--coordinator-root", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--self-check", action="store_true")
    args = parser.parse_args()
    if args.self_check:
        synthetic_boundary_check()
        print("PASS: target boundary, timestamp ties, as-of no-future, market-only mid, signed orientation")
        if args.coordinator_root is None:
            return 0
    if args.coordinator_root is None or args.output is None:
        parser.error("--coordinator-root and --output are required for measurement")

    runs = [measure_run(args.coordinator_root.resolve(), run_id) for run_id in RUN_IDS]
    payload = {
        "schema_version": 1,
        "experiment_id": "r1-20261107-125500z-r30m",
        "nodes": ["R30M.prepare", "R30M.measure"],
        "dataset_id": DATASET_ID,
        "permitted_interval_us": [TRAIN_START_US, TRAIN_END_US],
        "blocks": [list(block) for block in BLOCKS],
        "horizons_us": list(HORIZONS_US),
        "uncertainty": {
            "method": "60-second temporal-cluster sandwich SE of a ratio mean",
            "cluster_key": "fill_timestamp_us // 60000000",
            "formula": "sqrt(C/(C-1) * sum_c(U_c^2)) / total_weight; U_c=sum_c(weight*(x-mean))",
            "per_fill_weight": 1,
            "per_lot_weight": "fill quantity",
        },
        "runs": runs,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="\n") as stream:
        json.dump(payload, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")
    print(f"wrote {args.output}; analyzed {len(runs)} completed train runs")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
