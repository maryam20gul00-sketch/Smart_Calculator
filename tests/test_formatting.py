"""Unit tests for display formatting helpers."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta, timezone

import pytest

from calculator import Calculation, CalculationRequest, OperationType
from utils.formatting import format_expression, format_number, format_timestamp


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (15.0, "15"),
        (4.0, "4"),
        (2.5, "2.5"),
        (0.0, "0"),
        (-0.0, "0"),
        (0.1 + 0.2, "0.3"),
        (1 / 3, "0.333333333333"),
        (2 / 3, "0.666666666667"),
        (-17.25, "-17.25"),
        (1_000_000.0, "1000000"),
        (1e12, "1e+12"),
        (1e-7, "1e-07"),
        (1.5e300, "1.5e+300"),
    ],
)
def test_format_number(value: float, expected: str) -> None:
    assert format_number(value) == expected


def test_format_expression_uses_operation_symbol() -> None:
    calculation = Calculation(
        request=CalculationRequest(OperationType.DIVIDE, 10, 4),
        result=2.5,
        created_at=datetime.now(UTC),
    )
    assert format_expression(calculation) == "10 ÷ 4 = 2.5"


def test_format_expression_cleans_float_artefacts() -> None:
    calculation = Calculation(
        request=CalculationRequest(OperationType.ADD, 0.1, 0.2),
        result=0.1 + 0.2,
        created_at=datetime.now(UTC),
    )
    assert format_expression(calculation) == "0.1 + 0.2 = 0.3"


def test_format_timestamp() -> None:
    moment = datetime(2026, 12, 7, 14, 5, tzinfo=timezone(timedelta(hours=5)))
    assert format_timestamp(moment) == "7 Dec 2026, 14:05"
