"""Fee stress postprocessor for an existing zero-fee fill ledger."""

from collections.abc import Iterable, Mapping
from decimal import Decimal, InvalidOperation
from typing import Any


FEE_RATES_PER_LOT = (Decimal("0"), Decimal("0.1"), Decimal("0.5"))
VALID_SIDES = frozenset(("buy", "sell"))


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
