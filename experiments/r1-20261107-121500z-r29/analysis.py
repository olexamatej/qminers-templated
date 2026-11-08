"""Fee stress postprocessor for an existing zero-fee fill ledger."""

import argparse
import csv
import hashlib
import json
from collections.abc import Iterable, Mapping
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any


FEE_RATES_PER_LOT = (Decimal("0"), Decimal("0.1"), Decimal("0.5"))
VALID_SIDES = frozenset(("buy", "sell"))
TRACKER_SIDE_MAP = {"B": "buy", "A": "sell"}


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_tracker_fills(path: Path) -> list[dict[str, object]]:
    """Adapt the tracker's B/A and quantity columns to the canonical fee input."""
    rows: list[dict[str, object]] = []
    with path.open(newline="", encoding="utf-8") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames is None or not {"side", "quantity"}.issubset(reader.fieldnames):
            raise ValueError("tracker fills.csv must contain side and quantity columns")
        for row_number, row in enumerate(reader, start=2):
            try:
                side = TRACKER_SIDE_MAP[row["side"]]
            except KeyError:
                raise ValueError(f"row {row_number}: side must be 'B' or 'A'") from None
            try:
                filled_lots = int(row["quantity"])
            except (TypeError, ValueError):
                raise ValueError(f"row {row_number}: quantity must be a positive integer") from None
            rows.append({"side": side, "filled_lots": filled_lots})
    return rows


def _decimal(value: object, field: str) -> Decimal:
    if isinstance(value, bool):
        raise ValueError(f"{field} must be a finite number")
    try:
        result = value if isinstance(value, Decimal) else Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError(f"{field} must be a finite number") from None
    if not result.is_finite():
        raise ValueError(f"{field} must be a finite number")
    return result


def _number_text(value: Decimal) -> str:
    if value == 0:
        return "0"
    return format(value.normalize(), "f")


def fee_stress_summary(
    fill_rows: Iterable[Mapping[str, Any]],
    baseline_pnl: Decimal | int | float | str,
    engine_explicit_fee_per_lot: Decimal | int | float | str,
) -> dict[str, object]:
    """Apply hypothetical per-lot fees to an existing zero-fee baseline.

    Each row describes one match and contains ``side`` (``buy`` or ``sell``)
    and positive integer ``filled_lots``. The baseline PnL must come from the
    same run with explicit engine fees set to zero.
    """
    engine_fee = _decimal(engine_explicit_fee_per_lot, "engine_explicit_fee_per_lot")
    if engine_fee != 0:
        raise ValueError("engine_explicit_fee_per_lot must be zero for fee stress")

    base_pnl = _decimal(baseline_pnl, "baseline_pnl")
    lots_by_side = {"buy": 0, "sell": 0}
    match_count = 0

    for row_number, row in enumerate(fill_rows, start=1):
        try:
            side = row["side"]
            filled_lots = row["filled_lots"]
        except KeyError as exc:
            raise ValueError(f"fill row {row_number} is missing {exc.args[0]!r}") from None

        if not isinstance(side, str) or side not in VALID_SIDES:
            raise ValueError(f"fill row {row_number} side must be 'buy' or 'sell'")
        if isinstance(filled_lots, bool) or not isinstance(filled_lots, int) or filled_lots <= 0:
            raise ValueError(f"fill row {row_number} filled_lots must be a positive integer")

        lots_by_side[side] += filled_lots
        match_count += 1

    total_lots = lots_by_side["buy"] + lots_by_side["sell"]
    scenarios = []
    for rate in FEE_RATES_PER_LOT:
        hypothetical_fees = rate * total_lots
        scenarios.append(
            {
                "hypothetical_fee_per_lot": _number_text(rate),
                "additional_fees": _number_text(hypothetical_fees),
                "delta_from_baseline": _number_text(-hypothetical_fees),
                "stressed_pnl": _number_text(base_pnl - hypothetical_fees),
            }
        )

    return {
        "schema_version": 1,
        "engine_explicit_fee_per_lot": _number_text(engine_fee),
        "baseline_pnl": _number_text(base_pnl),
        "match_count": match_count,
        "filled_lots_by_side": lots_by_side,
        "total_filled_lots": total_lots,
        "scenarios": scenarios,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fills", required=True, type=Path, help="tracker fills.csv")
    parser.add_argument("--outcome", required=True, type=Path, help="tracker outcome.json")
    parser.add_argument("--run-id", required=True, help="immutable tracker run id")
    parser.add_argument(
        "--engine-explicit-fee-per-lot",
        required=True,
        help="explicit engine fee from the frozen run configuration (expected 0)",
    )
    parser.add_argument("--output", type=Path, help="write JSON here instead of stdout")
    args = parser.parse_args()

    outcome = json.loads(args.outcome.read_text(encoding="utf-8"))
    if outcome.get("status") != "completed" or outcome.get("exit_code") != 0:
        raise ValueError("tracker outcome must be completed with exit_code 0")
    metrics = outcome.get("metrics", {})
    if "pnl" not in metrics:
        raise ValueError("tracker outcome must provide metrics.pnl")
    fill_rows = read_tracker_fills(args.fills)
    summary = fee_stress_summary(
        fill_rows,
        baseline_pnl=metrics["pnl"],
        engine_explicit_fee_per_lot=args.engine_explicit_fee_per_lot,
    )
    if "own_fill_events" in metrics and summary["match_count"] != metrics["own_fill_events"]:
        raise ValueError("fill ledger row count does not match outcome.metrics.own_fill_events")
    if "traded_volume" in metrics and summary["total_filled_lots"] != metrics["traded_volume"]:
        raise ValueError("fill ledger lots do not match outcome.metrics.traded_volume")
    summary["provenance"] = {
        "run_id": args.run_id,
        "fills_sha256": _sha256(args.fills),
        "outcome_sha256": _sha256(args.outcome),
        "analysis_sha256": _sha256(Path(__file__)),
        "input_schema": ["side", "quantity"],
        "tracker_side_mapping": TRACKER_SIDE_MAP,
    }
    rendered = json.dumps(summary, indent=2, sort_keys=True) + "\n"
    if args.output is None:
        print(rendered, end="")
    else:
        args.output.write_text(rendered, encoding="utf-8")


if __name__ == "__main__":
    main()
