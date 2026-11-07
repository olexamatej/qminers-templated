"""Summarize one continuous train run across three fixed 40-minute blocks."""

from __future__ import annotations

import argparse
import bisect
import csv
import hashlib
import json
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any


TRAIN_START_US = 8_661
TRAIN_END_US = 7_200_000_000
BLOCK_EDGES_US = (TRAIN_START_US, 2_400_000_000, 4_800_000_000, TRAIN_END_US)
PNL_COLUMNS = ("timestamp_us", "elapsed_s", "pnl")
FILL_COLUMNS = ("timestamp_us", "order_id", "side", "price", "quantity", "cash", "inventory")


@dataclass(frozen=True)
class PnlPoint:
    timestamp_us: int
    pnl: Decimal


@dataclass(frozen=True)
class Fill:
    timestamp_us: int
    order_id: str
    side: str
    price: int
    quantity: int
    cash: int
    inventory: int


def _int_field(value: str, field: str, row_number: int) -> int:
    try:
        parsed = int(value)
    except (TypeError, ValueError) as error:
        raise ValueError(f"row {row_number}: {field} must be an integer") from error
    return parsed


def _decimal_field(value: str, field: str, row_number: int) -> Decimal:
    try:
        parsed = Decimal(value)
    except (InvalidOperation, TypeError) as error:
        raise ValueError(f"row {row_number}: {field} must be a decimal number") from error
    if not parsed.is_finite():
        raise ValueError(f"row {row_number}: {field} must be finite")
    return parsed


def read_pnl(path: Path) -> list[PnlPoint]:
    """Read and validate the tracker's timestamped PnL series."""
    points: list[PnlPoint] = []
    with path.open(newline="", encoding="utf-8") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames is None or not set(PNL_COLUMNS).issubset(reader.fieldnames):
            raise ValueError(f"pnl.csv must contain columns {', '.join(PNL_COLUMNS)}")
        for row_number, row in enumerate(reader, start=2):
            timestamp_us = _int_field(row["timestamp_us"], "timestamp_us", row_number)
            elapsed_s = _decimal_field(row["elapsed_s"], "elapsed_s", row_number)
            pnl = _decimal_field(row["pnl"], "pnl", row_number)
            expected_elapsed_us = Decimal(timestamp_us - TRAIN_START_US)
            if abs(elapsed_s * Decimal(1_000_000) - expected_elapsed_us) > Decimal("0.5"):
                raise ValueError(f"row {row_number}: elapsed_s disagrees with timestamp_us")
            if points and timestamp_us <= points[-1].timestamp_us:
                raise ValueError(f"row {row_number}: PnL timestamps must be strictly increasing")
            points.append(PnlPoint(timestamp_us, pnl))
    if not points:
        raise ValueError("pnl.csv has no observations")
    if points[0].timestamp_us != TRAIN_START_US:
        raise ValueError("pnl.csv must begin at the locked train start")
    if points[-1].timestamp_us >= TRAIN_END_US:
        raise ValueError("pnl.csv curve endpoint must be before the exclusive train end")
    return points


def read_fills(path: Path, actual_end_us: int) -> list[Fill]:
    """Read the tracker fill ledger and verify its cumulative cash/inventory."""
    fills: list[Fill] = []
    cash = 0
    inventory = 0
    with path.open(newline="", encoding="utf-8") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames is None or not set(FILL_COLUMNS).issubset(reader.fieldnames):
            raise ValueError(f"fills.csv must contain columns {', '.join(FILL_COLUMNS)}")
        for row_number, row in enumerate(reader, start=2):
            timestamp_us = _int_field(row["timestamp_us"], "timestamp_us", row_number)
            price = _int_field(row["price"], "price", row_number)
            quantity = _int_field(row["quantity"], "quantity", row_number)
            if timestamp_us < TRAIN_START_US or timestamp_us > actual_end_us:
                raise ValueError(f"row {row_number}: fill timestamp is outside the run")
            if fills and timestamp_us < fills[-1].timestamp_us:
                raise ValueError(f"row {row_number}: fill timestamps must be nondecreasing")
            if price <= 0 or quantity <= 0:
                raise ValueError(f"row {row_number}: price and quantity must be positive")
            side = row["side"]
            if side not in ("B", "A"):
                raise ValueError(f"row {row_number}: side must be B or A")
            sign = 1 if side == "B" else -1
            inventory += sign * quantity
            cash -= sign * quantity * price
            recorded_cash = _int_field(row["cash"], "cash", row_number)
            recorded_inventory = _int_field(row["inventory"], "inventory", row_number)
            if (recorded_cash, recorded_inventory) != (cash, inventory):
                raise ValueError(f"row {row_number}: cumulative cash/inventory does not reconcile")
            fills.append(Fill(timestamp_us, row["order_id"], side, price, quantity, cash, inventory))
    return fills


def _asof(points: list[PnlPoint], times: list[int], timestamp_us: int) -> tuple[int, Decimal]:
    index = bisect.bisect_right(times, timestamp_us) - 1
    if index < 0:
        raise ValueError(f"PnL curve has no point at or before {timestamp_us} us")
    point = points[index]
    return point.timestamp_us, point.pnl


def _block_fills(
    fills: list[Fill],
    start_us: int,
    nominal_end_us: int,
    exposure_end_us: int,
    initial_inventory: int,
) -> dict[str, Any]:
    terminal_block = nominal_end_us == TRAIN_END_US
    block_fills = [
        fill for fill in fills
        if fill.timestamp_us >= start_us
        and (fill.timestamp_us <= exposure_end_us if terminal_block else fill.timestamp_us < nominal_end_us)
    ]
    cursor_us = start_us
    position = initial_inventory
    peak_abs_inventory = abs(position)
    exposure_lot_us = 0
    for fill in block_fills:
        bounded_fill_us = min(fill.timestamp_us, exposure_end_us)
        exposure_lot_us += abs(position) * max(0, bounded_fill_us - cursor_us)
        cursor_us = max(cursor_us, bounded_fill_us)
        position = fill.inventory
        peak_abs_inventory = max(peak_abs_inventory, abs(position))
    exposure_lot_us += abs(position) * max(0, exposure_end_us - cursor_us)
    duration_us = exposure_end_us - start_us
    if duration_us <= 0:
        raise ValueError("block exposure duration must be positive")
    buy_volume = sum(fill.quantity for fill in block_fills if fill.side == "B")
    sell_volume = sum(fill.quantity for fill in block_fills if fill.side == "A")
    return {
        "fill_event_count": len(block_fills),
        "unique_order_count": len({fill.order_id for fill in block_fills}),
        "traded_volume": buy_volume + sell_volume,
        "buy_volume": buy_volume,
        "sell_volume": sell_volume,
        "start_inventory": initial_inventory,
        "end_inventory": position,
        "peak_abs_inventory": peak_abs_inventory,
        "exposure_lot_seconds": float(Decimal(exposure_lot_us) / Decimal(1_000_000)),
        "mean_abs_inventory": float(Decimal(exposure_lot_us) / Decimal(duration_us)),
        "exposure_duration_s": duration_us / 1_000_000,
        "post_window_drain_fill_events": sum(fill.timestamp_us >= nominal_end_us for fill in block_fills)
        if terminal_block else 0,
    }


def analyze(
    pnl_path: Path,
    outcome_path: Path,
    fills_path: Path | None = None,
) -> dict[str, Any]:
    """Create separate equity contributions for the three fixed train blocks."""
    points = read_pnl(pnl_path)
    outcome = json.loads(outcome_path.read_text(encoding="utf-8"))
    try:
        last_market_event_us = int(outcome["last_market_event_us"])
        actual_end_us = int(outcome["actual_end_us"])
    except (KeyError, TypeError, ValueError) as error:
        raise ValueError("outcome.json must provide last_market_event_us and actual_end_us") from error
    if last_market_event_us != points[-1].timestamp_us:
        raise ValueError("pnl.csv endpoint must match outcome.last_market_event_us")
    if actual_end_us < last_market_event_us:
        raise ValueError("actual_end_us cannot precede the last market event")
    if actual_end_us <= TRAIN_START_US:
        raise ValueError("actual_end_us must extend beyond the locked train start")
    metrics = outcome.get("metrics", {})
    if "pnl" in metrics:
        terminal_metrics_pnl = Decimal(str(metrics["pnl"]))
        if abs(points[-1].pnl - terminal_metrics_pnl) > Decimal("0.000000001"):
            raise ValueError("pnl.csv terminal value does not match outcome.metrics.pnl")

    fills = read_fills(fills_path, actual_end_us) if fills_path is not None else None
    if fills is not None:
        terminal_fill_cash = fills[-1].cash if fills else 0
        terminal_fill_inventory = fills[-1].inventory if fills else 0
        for field, value in (("cash", terminal_fill_cash), ("inventory", terminal_fill_inventory)):
            if field in metrics and int(metrics[field]) != value:
                raise ValueError(f"fills.csv terminal {field} does not match outcome.metrics.{field}")
    times = [point.timestamp_us for point in points]
    blocks: list[dict[str, Any]] = []
    inventory = 0
    fill_index = 0
    for index, (start_us, nominal_end_us) in enumerate(zip(BLOCK_EDGES_US, BLOCK_EDGES_US[1:])):
        start_curve_us, start_pnl = _asof(points, times, start_us)
        terminal_block = index == len(BLOCK_EDGES_US) - 2
        if terminal_block:
            end_curve_us, end_pnl = points[-1].timestamp_us, points[-1].pnl
            exposure_end_us = actual_end_us
            if exposure_end_us <= start_us:
                raise ValueError("actual_end_us must extend into the final train block")
        else:
            end_curve_us, end_pnl = _asof(points, times, nominal_end_us)
            exposure_end_us = nominal_end_us
        block: dict[str, Any] = {
            "index": index + 1,
            "label": f"train_{index + 1}",
            "start_us": start_us,
            "end_us_exclusive": nominal_end_us,
            "start_curve_timestamp_us": start_curve_us,
            "end_curve_timestamp_us": end_curve_us,
            "start_pnl": float(start_pnl),
            "end_pnl": float(end_pnl),
            "contribution_pnl": float(end_pnl - start_pnl),
            "terminal_block": terminal_block,
            "valuation_coordinate_us": actual_end_us if terminal_block else end_curve_us,
        }
        if fills is None:
            block["fills"] = None
        else:
            while fill_index < len(fills) and fills[fill_index].timestamp_us < start_us:
                inventory = fills[fill_index].inventory
                fill_index += 1
            block["fills"] = _block_fills(
                fills, start_us, nominal_end_us, exposure_end_us, inventory
            )
            while fill_index < len(fills) and fills[fill_index].timestamp_us < nominal_end_us:
                inventory = fills[fill_index].inventory
                fill_index += 1
            if terminal_block:
                while fill_index < len(fills) and fills[fill_index].timestamp_us <= actual_end_us:
                    inventory = fills[fill_index].inventory
                    fill_index += 1
        blocks.append(block)

    worst_pnl_block = min(blocks, key=lambda block: block["contribution_pnl"])
    worst_exposure_block = None
    if fills is not None:
        worst_exposure_block = max(
            blocks, key=lambda block: block["fills"]["peak_abs_inventory"]
        )
    return {
        "schema_version": 1,
        "source": {
            "pnl_csv_schema": list(PNL_COLUMNS),
            "fills_csv_schema": list(FILL_COLUMNS) if fills is not None else None,
            "fill_ledger_available": fills is not None,
            "pnl_points": len(points),
        },
        "train_interval_us": {"start_inclusive": TRAIN_START_US, "end_exclusive": TRAIN_END_US},
        "block_edges_us": list(BLOCK_EDGES_US),
        "terminal": {
            "last_market_event_us": last_market_event_us,
            "curve_timestamp_us": points[-1].timestamp_us,
            "valuation_coordinate_us": actual_end_us,
            "eof_drain_us": actual_end_us - last_market_event_us,
            "split_end_us": TRAIN_END_US,
            "post_split_drain_us": max(0, actual_end_us - TRAIN_END_US),
            "pnl": float(points[-1].pnl),
        },
        "blocks": blocks,
        "worst_pnl_contribution_block": worst_pnl_block["label"],
        "worst_exposure_block": worst_exposure_block["label"] if worst_exposure_block else None,
        "accounts_summed": False,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pnl", required=True, type=Path, help="tracker pnl.csv")
    parser.add_argument("--outcome", required=True, type=Path, help="tracker outcome.json")
    parser.add_argument("--fills", type=Path, help="optional tracker fills.csv")
    parser.add_argument("--run-id", required=True, help="immutable tracker run id")
    parser.add_argument("--output", type=Path, help="write JSON here instead of stdout")
    args = parser.parse_args()
    result = analyze(args.pnl, args.outcome, args.fills)
    inputs = {"pnl.csv": args.pnl, "outcome.json": args.outcome}
    if args.fills is not None:
        inputs["fills.csv"] = args.fills
    result["provenance"] = {
        "run_id": args.run_id,
        "input_sha256": {
            name: hashlib.sha256(path.read_bytes()).hexdigest()
            for name, path in inputs.items()
        },
        "analysis_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    rendered = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output is None:
        print(rendered, end="")
    else:
        args.output.write_text(rendered, encoding="utf-8")


if __name__ == "__main__":
    main()
