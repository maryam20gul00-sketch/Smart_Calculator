"""Display formatting helpers for numbers, expressions, and timestamps."""

from __future__ import annotations

import math
from datetime import datetime

from calculator.models import Calculation

PLACEHOLDER = "—"


def format_number(value: float) -> str:
    """Format a float for display.

    Uses up to 12 significant digits so binary floating-point artefacts such
    as ``0.30000000000000004`` appear as ``0.3``. Trailing zeros are dropped
    and very large or small magnitudes switch to scientific notation.
    Negative zero and zero both render as ``"0"``.
    """
    number = float(value)

    if number == 0.0:
        return "0"

    if not math.isfinite(number):
        return str(number)

    return f"{number:.12g}"


def format_operand(value: float | None) -> str:
    """Format one operand of a request.

    Successful calculations always carry numeric operands; ``None`` can only
    appear on a request that failed validation and is never shown as a result.
    """
    if value is None:
        return PLACEHOLDER
    return format_number(value)


def format_expression(calculation: Calculation) -> str:
    """Build an expression such as ``"10 + 5 = 15"`` for display."""
    request = calculation.request
    return (
        f"{format_operand(request.left)} {request.operation.symbol} "
        f"{format_operand(request.right)} = {format_number(calculation.result)}"
    )


def format_timestamp(moment: datetime) -> str:
    """Format a timestamp as local ``"17 Dec 2026, 14:05"``."""
    return moment.strftime("%d %b %Y, %H:%M").lstrip("0")
