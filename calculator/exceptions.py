"""Domain exceptions for the Smart Calculator.

The interface layer catches :class:`CalculatorError` and shows the exception's
message to the user. Messages on these exceptions are therefore written to be
safe and friendly for display.
"""

from __future__ import annotations


class CalculatorError(Exception):
    """Base class for all expected calculation failures."""


class InvalidInputError(CalculatorError):
    """Raised when an operand or operation is missing or not valid."""


class DivisionByZeroError(CalculatorError):
    """Raised when a calculation attempts to divide by zero."""


class ResultOutOfRangeError(CalculatorError):
    """Raised when a result cannot be represented as a finite number."""
