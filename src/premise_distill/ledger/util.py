"""Numeric helpers shared by the ledger parser and matcher."""

from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP

D4 = Decimal("0.0001")
D2 = Decimal("0.01")


def quantize_places(value: Decimal, places: int) -> Decimal:
    """Round ``value`` half-up to ``places`` decimals and normalise ``-0``."""
    exponent = Decimal(1).scaleb(-places)
    rounded = value.quantize(exponent, rounding=ROUND_HALF_UP)
    if rounded == 0:
        rounded = abs(rounded)
    return rounded


def decimal_to_float(value: Decimal) -> float:
    """Convert a quantised Decimal to a JSON number (always a float)."""
    if value == 0:
        return 0.0
    return float(value)
