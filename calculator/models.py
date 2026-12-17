"""Immutable value objects used by the calculator domain.

Keeping these classes in an imported module (rather than in ``app.py``) gives
them a stable identity across Streamlit reruns.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum


class OperationType(StrEnum):
    """The four arithmetic operations supported by Smart Calculator."""

    ADD = "add"
    SUBTRACT = "subtract"
    MULTIPLY = "multiply"
    DIVIDE = "divide"

    @property
    def symbol(self) -> str:
        """Return the typographic operator used in expressions."""
        return _SYMBOLS[self]

    @property
    def label(self) -> str:
        """Return the human-readable operation name."""
        return _LABELS[self]


_SYMBOLS: dict[OperationType, str] = {
    OperationType.ADD: "+",
    OperationType.SUBTRACT: "−",
    OperationType.MULTIPLY: "×",
    OperationType.DIVIDE: "÷",
}

_LABELS: dict[OperationType, str] = {
    OperationType.ADD: "Add",
    OperationType.SUBTRACT: "Subtract",
    OperationType.MULTIPLY: "Multiply",
    OperationType.DIVIDE: "Divide",
}


@dataclass(frozen=True)
class CalculationRequest:
    """A request to apply an operation to two operands.

    Operands are stored exactly as supplied by the caller. The interface may
    pass ``None`` for a missing input; :class:`calculator.Calculator`
    validates and normalises both operands before doing any arithmetic.
    """

    operation: OperationType
    left: float | None
    right: float | None


@dataclass(frozen=True)
class Calculation:
    """An immutable record of one successful calculation."""

    request: CalculationRequest
    result: float
    created_at: datetime
