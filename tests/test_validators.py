"""Unit tests for validation helpers."""

from __future__ import annotations

import pytest

from calculator import InvalidInputError, OperationType
from utils.validators import (
    parse_number,
    validate_operand,
    validate_operands,
    validate_operation,
)


@pytest.mark.parametrize(
    ("value", "expected"),
    [(10, 10.0), (2.5, 2.5), (-4, -4.0), (0, 0.0), (0.1, 0.1)],
)
def test_validate_operand_accepts_numbers(value: object, expected: float) -> None:
    assert validate_operand(value, "first number") == expected


@pytest.mark.parametrize("value", [True, False, "10", [], {}, object()])
def test_validate_operand_rejects_non_numbers(value: object) -> None:
    with pytest.raises(InvalidInputError, match=r"must be a valid number"):
        validate_operand(value, "first number")


@pytest.mark.parametrize("value", [float("nan"), float("inf"), float("-inf")])
def test_validate_operand_rejects_non_finite_values(value: float) -> None:
    with pytest.raises(InvalidInputError, match=r"must be a finite number"):
        validate_operand(value, "second number")


def test_validate_operand_reports_missing_value() -> None:
    with pytest.raises(InvalidInputError, match=r"^First number is required\.$"):
        validate_operand(None, "first number")


def test_validate_operands_checks_both() -> None:
    assert validate_operands(1, 2.5) == (1.0, 2.5)
    with pytest.raises(InvalidInputError, match="Second number"):
        validate_operands(1, None)


@pytest.mark.parametrize(
    ("text", "expected"),
    [("10", 10.0), (" 2.5 ", 2.5), ("-3.25", -3.25), ("1e3", 1000.0), (7, 7.0)],
)
def test_parse_number_accepts_valid_text(text: object, expected: float) -> None:
    assert parse_number(text, "first number") == expected


@pytest.mark.parametrize("text", ["", "   ", None])
def test_parse_number_rejects_empty_text(text: object) -> None:
    with pytest.raises(InvalidInputError, match=r"^First number is required\.$"):
        parse_number(text, "first number")


@pytest.mark.parametrize("text", ["abc", "12abc", "1,5", True, float("nan")])
def test_parse_number_rejects_invalid_or_non_finite_values(text: object) -> None:
    with pytest.raises(InvalidInputError):
        parse_number(text, "second number")


def test_parse_number_reports_non_finite_text() -> None:
    with pytest.raises(InvalidInputError, match=r"must be a finite number"):
        parse_number("inf", "first number")


def test_validate_operation_accepts_enum_and_plain_value() -> None:
    assert validate_operation(OperationType.DIVIDE) is OperationType.DIVIDE
    assert validate_operation("divide") is OperationType.DIVIDE
    assert validate_operation(" MULTIPLY ") is OperationType.MULTIPLY


@pytest.mark.parametrize("value", ["modulo", "", None, 3, object()])
def test_validate_operation_rejects_unknown_values(value: object) -> None:
    with pytest.raises(InvalidInputError, match="isn't supported"):
        validate_operation(value)
