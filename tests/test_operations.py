"""Unit tests for the pure calculation domain."""

from __future__ import annotations

import math
from dataclasses import FrozenInstanceError

import pytest

from calculator import (
    CalculationRequest,
    Calculator,
    CalculatorError,
    DivisionByZeroError,
    InvalidInputError,
    OperationType,
    ResultOutOfRangeError,
)
from calculator import operations as ops


@pytest.fixture()
def calculator() -> Calculator:
    return Calculator()


# ---------------------------------------------------------------------------
# Core examples from the project brief
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    ("operation", "left", "right", "expected"),
    [
        (OperationType.ADD, 10, 5, 15),
        (OperationType.SUBTRACT, 10, 5, 5),
        (OperationType.MULTIPLY, 10, 5, 50),
        (OperationType.DIVIDE, 10, 5, 2),
        (OperationType.ADD, 2.5, 1.5, 4),
        (OperationType.ADD, 0.1, 0.2, 0.30000000000000004),
        (OperationType.SUBTRACT, 5, 10, -5),
        (OperationType.MULTIPLY, -4, 2.5, -10),
        (OperationType.DIVIDE, -9, 2, -4.5),
        (OperationType.ADD, 0, 0, 0),
        (OperationType.MULTIPLY, 0, 99, 0),
        (OperationType.DIVIDE, 0, 5, 0),
    ],
)
def test_calculator_returns_expected_results(
    calculator: Calculator,
    operation: OperationType,
    left: float,
    right: float,
    expected: float,
) -> None:
    calculation = calculator.calculate(CalculationRequest(operation, left, right))
    assert calculation.result == pytest.approx(expected)
    assert calculation.request.operation is operation
    assert calculation.request.left == float(left)
    assert calculation.request.right == float(right)


def test_original_function_names_are_available_as_methods() -> None:
    assert Calculator.add(10, 5) == 15
    assert Calculator.subtract(10, 5) == 5
    assert Calculator.multiply(10, 5) == 50
    assert Calculator.divide(10, 5) == 2


def test_calculation_records_are_immutable(calculator: Calculator) -> None:
    calculation = calculator.calculate(CalculationRequest(OperationType.ADD, 1, 2))
    with pytest.raises(FrozenInstanceError):
        calculation.result = 99  # type: ignore[misc]


def test_timestamp_is_timezone_aware(calculator: Calculator) -> None:
    calculation = calculator.calculate(CalculationRequest(OperationType.ADD, 1, 2))
    assert calculation.created_at.tzinfo is not None


# ---------------------------------------------------------------------------
# Division by zero
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("divisor", [0, 0.0, -0.0])
def test_division_by_zero_raises_clean_error(divisor: float) -> None:
    with pytest.raises(DivisionByZeroError) as exc_info:
        Calculator.divide(10, divisor)

    assert "Division by zero isn't allowed" in str(exc_info.value)
    assert isinstance(exc_info.value, CalculatorError)


def test_calculator_maps_division_by_zero(calculator: Calculator) -> None:
    with pytest.raises(DivisionByZeroError):
        calculator.calculate(CalculationRequest(OperationType.DIVIDE, 10, 0))


def test_tiny_non_zero_divisor_is_allowed(calculator: Calculator) -> None:
    calculation = calculator.calculate(
        CalculationRequest(OperationType.DIVIDE, 1e-300, 1e-310)
    )
    assert calculation.result == pytest.approx(1e10)


# ---------------------------------------------------------------------------
# Overflow and negative zero
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    ("operation", "left", "right"),
    [
        (OperationType.MULTIPLY, 1e308, 10),
        (OperationType.ADD, 1e308, 1e308),
        (OperationType.DIVIDE, 1e308, 1e-308),
    ],
)
def test_results_that_overflow_are_rejected(
    calculator: Calculator,
    operation: OperationType,
    left: float,
    right: float,
) -> None:
    with pytest.raises(ResultOutOfRangeError) as exc_info:
        calculator.calculate(CalculationRequest(operation, left, right))

    assert "too large" in str(exc_info.value)


def test_negative_zero_is_normalised(calculator: Calculator) -> None:
    calculation = calculator.calculate(
        CalculationRequest(OperationType.MULTIPLY, -0.0, 5)
    )
    assert calculation.result == 0.0
    assert math.copysign(1.0, calculation.result) == 1.0


# ---------------------------------------------------------------------------
# Invalid input and operations
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("bad_value", [None, "10", True, float("nan"), float("inf")])
def test_invalid_operands_raise_invalid_input(
    calculator: Calculator, bad_value: object
) -> None:
    request = CalculationRequest(OperationType.ADD, bad_value, 5)  # type: ignore[arg-type]
    with pytest.raises(InvalidInputError):
        calculator.calculate(request)


def test_missing_first_operand_message(calculator: Calculator) -> None:
    with pytest.raises(InvalidInputError, match=r"^First number is required\.$"):
        calculator.calculate(
            CalculationRequest(OperationType.ADD, None, 5)  # type: ignore[arg-type]
        )


def test_zero_is_a_valid_operand() -> None:
    assert ops.add(0, 0) == 0


def test_unsupported_operation_string_is_rejected(calculator: Calculator) -> None:
    request = CalculationRequest("modulo", 10, 3)  # type: ignore[arg-type]
    with pytest.raises(InvalidInputError, match="isn't supported"):
        calculator.calculate(request)


def test_non_request_object_is_rejected(calculator: Calculator) -> None:
    with pytest.raises(InvalidInputError, match="not valid"):
        calculator.calculate("10 + 5")  # type: ignore[arg-type]


def test_registry_covers_every_operation() -> None:
    assert set(ops.OPERATIONS) == set(OperationType)
    assert Calculator.supported_operations() == tuple(OperationType)


def test_operation_metadata() -> None:
    assert OperationType.ADD.symbol == "+"
    assert OperationType.SUBTRACT.symbol == "−"
    assert OperationType.MULTIPLY.symbol == "×"
    assert OperationType.DIVIDE.symbol == "÷"
    assert OperationType.DIVIDE.label == "Divide"


def test_operation_type_accepts_plain_string_in_request(calculator: Calculator) -> None:
    request = CalculationRequest("multiply", 6, 7)  # type: ignore[arg-type]
    calculation = calculator.calculate(request)
    assert calculation.result == 42
    assert calculation.request.operation is OperationType.MULTIPLY
