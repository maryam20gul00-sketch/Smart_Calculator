"""Pure calculation domain for Smart Calculator."""

from calculator.exceptions import (
    CalculatorError,
    DivisionByZeroError,
    InvalidInputError,
    ResultOutOfRangeError,
)
from calculator.models import Calculation, CalculationRequest, OperationType
from calculator.operations import Calculator

__all__ = [
    "Calculation",
    "CalculationRequest",
    "Calculator",
    "CalculatorError",
    "DivisionByZeroError",
    "InvalidInputError",
    "OperationType",
    "ResultOutOfRangeError",
]
