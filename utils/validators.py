"""Input validation helpers shared by the calculator and the interface."""

from __future__ import annotations

import math

from calculator.exceptions import InvalidInputError
from calculator.models import OperationType

UNSUPPORTED_OPERATION_MESSAGE = (
    "That operation isn't supported. Choose Add, Subtract, Multiply, or Divide."
)


def _display_name(field_name: str) -> str:
    """Turn ``"first number"`` into ``"First number"`` for messages."""
    cleaned = field_name.strip() or "value"
    return cleaned[0].upper() + cleaned[1:]


def validate_operand(value: object, field_name: str = "number") -> float:
    """Validate and normalise a single operand.

    Accepts ``int`` and ``float`` (but not ``bool``), rejects missing values
    and non-finite numbers, and always returns a ``float``.

    Raises:
        InvalidInputError: If the value is missing, not numeric, or not finite.
    """
    label = _display_name(field_name)

    if value is None:
        raise InvalidInputError(f"{label} is required.")

    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise InvalidInputError(f"{label} must be a valid number.")

    number = float(value)
    if not math.isfinite(number):
        raise InvalidInputError(f"{label} must be a finite number.")

    return number


def validate_operands(
    left: object,
    right: object,
) -> tuple[float, float]:
    """Validate both operands and return them as floats."""
    return (
        validate_operand(left, "first number"),
        validate_operand(right, "second number"),
    )


def parse_number(text: object, field_name: str = "number") -> float:
    """Convert user-entered text to a validated float.

    The Streamlit number inputs already return numeric values or ``None``;
    this helper keeps text-based input (tests, future interfaces) consistent
    with the same validation rules and messages.

    Raises:
        InvalidInputError: If the text is empty, not a number, or not finite.
    """
    label = _display_name(field_name)

    if text is None:
        raise InvalidInputError(f"{label} is required.")

    if isinstance(text, bool):
        raise InvalidInputError(f"{label} must be a valid number.")

    if isinstance(text, (int, float)):
        return validate_operand(text, field_name)

    cleaned = str(text).strip()
    if not cleaned:
        raise InvalidInputError(f"{label} is required.")

    try:
        number = float(cleaned)
    except ValueError as exc:
        raise InvalidInputError(f"{label} must be a valid number.") from exc

    return validate_operand(number, field_name)


def validate_operation(value: object) -> OperationType:
    """Return a valid :class:`OperationType` or raise a friendly error."""
    if isinstance(value, OperationType):
        return value

    if isinstance(value, str):
        try:
            return OperationType(value.strip().lower())
        except ValueError as exc:
            raise InvalidInputError(UNSUPPORTED_OPERATION_MESSAGE) from exc

    raise InvalidInputError(UNSUPPORTED_OPERATION_MESSAGE)
