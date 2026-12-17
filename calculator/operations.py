"""Arithmetic operations and the stateless Calculator service.

This module is deliberately free of Streamlit imports so the calculation
logic can be reused and tested on its own.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from datetime import datetime

from calculator.exceptions import (
    CalculatorError,
    DivisionByZeroError,
    InvalidInputError,
    ResultOutOfRangeError,
)
from calculator.models import Calculation, CalculationRequest, OperationType
from utils.validators import validate_operand, validate_operation

DIVISION_BY_ZERO_MESSAGE = (
    "Division by zero isn't allowed. Enter a non-zero second number."
)
RESULT_OUT_OF_RANGE_MESSAGE = (
    "The result is too large to calculate. Try smaller numbers."
)


# ---------------------------------------------------------------------------
# Pure functions — the improved versions of the original calculator logic
# ---------------------------------------------------------------------------
def add(left: float, right: float) -> float:
    """Return the sum of two numbers."""
    return left + right


def subtract(left: float, right: float) -> float:
    """Return the difference of two numbers."""
    return left - right


def multiply(left: float, right: float) -> float:
    """Return the product of two numbers."""
    return left * right


def divide(left: float, right: float) -> float:
    """Return the quotient of two numbers.

    Raises:
        DivisionByZeroError: If ``right`` is zero (including ``-0.0``).
    """
    if right == 0.0:
        raise DivisionByZeroError(DIVISION_BY_ZERO_MESSAGE)
    return left / right


OperationFunction = Callable[[float, float], float]

# Maps every supported operation to its implementation. Adding a new operation
# means adding one enum member and one entry here.
OPERATIONS: dict[OperationType, OperationFunction] = {
    OperationType.ADD: add,
    OperationType.SUBTRACT: subtract,
    OperationType.MULTIPLY: multiply,
    OperationType.DIVIDE: divide,
}


class Calculator:
    """Stateless service that validates and performs calculations.

    The four core operations are available as static methods
    (``Calculator.add(10, 5)``) and through :meth:`calculate`, which adds
    validation, dispatch, overflow detection, and record creation.
    """

    add = staticmethod(add)
    subtract = staticmethod(subtract)
    multiply = staticmethod(multiply)
    divide = staticmethod(divide)

    @staticmethod
    def supported_operations() -> tuple[OperationType, ...]:
        """Return the supported operations in display order."""
        return tuple(OPERATIONS)

    def calculate(self, request: CalculationRequest) -> Calculation:
        """Validate and execute a calculation request.

        Args:
            request: The operation and two operands to calculate.

        Returns:
            An immutable :class:`Calculation` with normalised float operands
            and a timezone-aware timestamp.

        Raises:
            InvalidInputError: The request, operation, or operands are invalid.
            DivisionByZeroError: The operation is division and the divisor is 0.
            ResultOutOfRangeError: The result is infinite or cannot be computed.
        """
        if not isinstance(request, CalculationRequest):
            raise InvalidInputError("The calculation request is not valid.")

        operation = validate_operation(request.operation)
        left = validate_operand(request.left, "first number")
        right = validate_operand(request.right, "second number")

        operation_function = OPERATIONS.get(operation)
        if operation_function is None:  # Defensive: registry and enum out of sync.
            raise InvalidInputError(
                "That operation isn't supported. "
                "Choose Add, Subtract, Multiply, or Divide."
            )

        try:
            result = operation_function(left, right)
        except CalculatorError:
            raise
        except ZeroDivisionError as exc:
            raise DivisionByZeroError(DIVISION_BY_ZERO_MESSAGE) from exc
        except (ArithmeticError, ValueError) as exc:
            raise ResultOutOfRangeError(RESULT_OUT_OF_RANGE_MESSAGE) from exc

        if not math.isfinite(result):
            raise ResultOutOfRangeError(RESULT_OUT_OF_RANGE_MESSAGE)

        # Normalise negative zero so the interface never shows "-0".
        if result == 0.0:
            result = 0.0

        normalised_request = CalculationRequest(
            operation=operation,
            left=left,
            right=right,
        )
        return Calculation(
            request=normalised_request,
            result=result,
            created_at=datetime.now().astimezone(),
        )
