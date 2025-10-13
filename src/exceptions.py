"""Custom exception classes for the calculator with defensive programming.

These exceptions carry an optional ``context`` dictionary with non-sensitive
details that help diagnose issues without exposing private data.
"""

from __future__ import annotations

from typing import Any


class CalculatorError(Exception):
    """Base exception for all calculator-related errors.

    Args:
        message: Human-readable error message.
        context: Optional context for debugging (operands, operation, etc.).
    """

    def __init__(self, message: str, context: dict[str, Any] | None = None):
        super().__init__(message)
        self.context = context or {}


class InvalidInputError(CalculatorError):
    """Raised when input parameters are invalid (type, NaN/inf, domain, etc.)."""

    pass


class DivisionByZeroError(CalculatorError):
    """Raised when attempting to divide by zero or value too close to zero."""

    pass


class OverflowError(CalculatorError):
    """Raised when calculation results in overflow (infinite magnitude)."""

    pass


class UnderflowError(CalculatorError):
    """Raised when calculation underflows to an unreasonably small non-zero value."""

    pass
