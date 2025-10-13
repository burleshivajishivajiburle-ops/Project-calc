"""Core arithmetic operations with defensive programming.

Implements:
- Input validation (guard clauses)
- Pre-/post-condition checks
- Custom exceptions with context
- Logging at error boundaries
- Design by Contract assertions
"""

from __future__ import annotations

import logging
import math
from typing import Union

from src.exceptions import (
    DivisionByZeroError,
    InvalidInputError,
    OverflowError,
    UnderflowError,
)

# Set up logging
logger = logging.getLogger(__name__)

Number = Union[int, float]

# Constants for validation
MAX_SAFE_NUMBER = 1e308  # Close to float max
MIN_SAFE_NUMBER = -1e308
EPSILON = 1e-15  # For floating point comparison


def _validate_input(value: Number, param_name: str) -> None:
    """Guard clause for input validation.

    Raises InvalidInputError if the value is not a finite number.
    """
    if not isinstance(value, (int, float)):
        raise InvalidInputError(
            f"Parameter '{param_name}' must be a number",
            {"value": value, "type": type(value).__name__},
        )
    # bool is subclass of int; accept it but treat explicitly as int
    if isinstance(value, bool):
        raise InvalidInputError(
            f"Parameter '{param_name}' must be numeric, not bool",
            {"value": value, "type": type(value).__name__},
        )
    if math.isnan(value):
        raise InvalidInputError(
            f"Parameter '{param_name}' cannot be NaN",
            {"value": value, "param": param_name},
        )
    if math.isinf(value):
        raise InvalidInputError(
            f"Parameter '{param_name}' cannot be infinite",
            {"value": value, "param": param_name},
        )


def _check_overflow(result: float, operation: str, a: Number, b: Number) -> None:
    """Check for overflow/underflow conditions and raise custom errors."""
    if math.isinf(result):
        logger.error(f"Overflow in {operation}: {a} and {b} -> {result}")
        raise OverflowError(
            f"Result overflow in {operation}",
            {"operation": operation, "operands": [a, b], "result": result},
        )

    # Underflow: extremely small non-zero result when inputs weren't tiny
    min_input_mag = min(abs(a), abs(b)) if a != 0 and b != 0 else 0
    if result != 0 and abs(result) < EPSILON and min_input_mag > EPSILON:
        logger.warning(f"Potential underflow in {operation}: {a} and {b} -> {result}")
        raise UnderflowError(
            f"Result underflow in {operation}",
            {"operation": operation, "operands": [a, b], "result": result},
        )


def add(a: Number, b: Number) -> Number:
    """Return the sum of a and b with validation and overflow checks."""
    _validate_input(a, "a")
    _validate_input(b, "b")
    logger.debug(f"Adding {a} + {b}")
    try:
        result = a + b
    except Exception as e:
        logger.error(f"Addition failed: {e}")
        raise InvalidInputError("Addition failed", {"a": a, "b": b, "error": str(e)})

    _check_overflow(float(result), "addition", a, b)

    # Preserve int type when both inputs are integers and the result is integral
    if isinstance(a, int) and isinstance(b, int) and float(result).is_integer():
        result = int(result)

    if not isinstance(result, (int, float)):
        raise InvalidInputError("Addition produced non-numeric result", {"a": a, "b": b, "result": result})
    logger.debug(f"Addition result: {result}")
    return result


def subtract(a: Number, b: Number) -> Number:
    """Return a - b with validation and overflow checks."""
    _validate_input(a, "a")
    _validate_input(b, "b")
    logger.debug(f"Subtracting {a} - {b}")
    try:
        result = a - b
    except Exception as e:
        logger.error(f"Subtraction failed: {e}")
        raise InvalidInputError("Subtraction failed", {"a": a, "b": b, "error": str(e)})

    _check_overflow(float(result), "subtraction", a, b)
    if isinstance(a, int) and isinstance(b, int) and float(result).is_integer():
        result = int(result)
    if not isinstance(result, (int, float)):
        raise InvalidInputError("Subtraction produced non-numeric result", {"a": a, "b": b, "result": result})
    logger.debug(f"Subtraction result: {result}")
    return result


def multiply(a: Number, b: Number) -> Number:
    """Return a * b with validation, special-case handling, and overflow checks."""
    _validate_input(a, "a")
    _validate_input(b, "b")
    logger.debug(f"Multiplying {a} * {b}")

    # Early returns for contracts
    if a == 0 or b == 0:
        logger.debug("Multiply by zero -> 0")
        return 0
    if a == 1:
        logger.debug("Multiply by one -> b")
        return b
    if b == 1:
        logger.debug("Multiply by one -> a")
        return a

    try:
        result = a * b
    except Exception as e:
        logger.error(f"Multiplication failed: {e}")
        raise InvalidInputError("Multiplication failed", {"a": a, "b": b, "error": str(e)})

    _check_overflow(float(result), "multiplication", a, b)
    if isinstance(a, int) and isinstance(b, int) and float(result).is_integer():
        result = int(result)
    if not isinstance(result, (int, float)):
        raise InvalidInputError("Multiplication produced non-numeric result", {"a": a, "b": b, "result": result})
    logger.debug(f"Multiplication result: {result}")
    return result


def divide(a: Number, b: Number) -> float:
    """Return a / b as float with validation and zero checks."""
    _validate_input(a, "a")
    _validate_input(b, "b")

    # Division by zero and near-zero (LBYL)
    if b == 0:
        logger.error(f"Division by zero attempted: {a} / {b}")
        raise DivisionByZeroError("Cannot divide by zero", {"dividend": a, "divisor": b})
    if abs(b) < EPSILON:
        logger.warning(f"Divisor too small: {a} / {b}")
        raise DivisionByZeroError(
            "Cannot divide by number too close to zero",
            {"dividend": a, "divisor": b, "threshold": EPSILON},
        )

    logger.debug(f"Dividing {a} / {b}")

    if a == 0:
        return 0.0

    try:
        result = a / b
    except Exception as e:
        logger.error(f"Division failed: {e}")
        raise InvalidInputError("Division failed", {"a": a, "b": b, "error": str(e)})

    _check_overflow(float(result), "division", a, b)
    result_f = float(result)
    if not isinstance(result_f, float):
        raise InvalidInputError("Division produced non-float result", {"a": a, "b": b, "result": result})
    # Contract checks (non-fatal in production but helpful for correctness)
    if b == 1 and not (abs(result_f - a) < EPSILON):
        logger.warning("Division contract violated: a / 1 != a", {"a": a, "result": result_f})
    if a == 0 and result_f != 0.0:
        logger.warning("Division contract violated: 0 / b != 0.0", {"b": b, "result": result_f})
    logger.debug(f"Division result: {result_f}")
    return result_f
