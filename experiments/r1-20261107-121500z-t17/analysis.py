"""Small, deterministic checks for the T17 no-trade account result."""

from collections.abc import Mapping
from typing import Any

from simulator.models import SimulationResult


ZERO_ACCOUNT_FIELDS = (
    "cash",
    "inventory",
    "pnl",
    "breach_penalty",
    "fills",
    "traded_volume",
)


def summarize_no_trade_result(result: SimulationResult | Mapping[str, Any]) -> dict[str, int | float]:
    """Return the account fields whose values must remain zero for T17."""
    values = result if isinstance(result, Mapping) else result.model_dump(mode="python")
    missing = [field for field in ZERO_ACCOUNT_FIELDS if field not in values]
    if missing:
        raise ValueError(f"Simulation result is missing required account fields: {missing}")
    return {field: values[field] for field in ZERO_ACCOUNT_FIELDS}


def assert_no_trade_result(result: SimulationResult | Mapping[str, Any]) -> dict[str, int | float]:
    """Raise when an engine result records any user-side trading or account value."""
    account = summarize_no_trade_result(result)
    nonzero = {field: value for field, value in account.items() if value != 0}
    if nonzero:
        raise AssertionError(f"No-trade account contains nonzero values: {nonzero}")
    return account
