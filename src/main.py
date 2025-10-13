"""CLI entry point with defensive programming and structured error handling."""

from __future__ import annotations

import argparse
import logging
import math
import sys
from typing import Callable

from src.exceptions import CalculatorError, DivisionByZeroError, InvalidInputError
from src.operations import add, divide, multiply, subtract

# Configure logging
logger = logging.getLogger(__name__)


def setup_logging(verbose: bool = False) -> None:
    """Configure logging with appropriate level and stderr handler."""
    # Remove any pre-existing handlers (useful for repeated invocations in tests)
    for h in logging.root.handlers[:]:
        logging.root.removeHandler(h)

    if verbose:
        logging.basicConfig(
            level=logging.DEBUG,
            format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            handlers=[logging.StreamHandler(sys.stderr)],
            force=True,
        )
    else:
        logging.basicConfig(level=logging.CRITICAL + 1, handlers=[], force=True)


def validate_operation_args(a: str, b: str) -> tuple[float, float]:
    """Validate and convert string arguments to finite floats."""
    try:
        va = float(a)
        vb = float(b)
    except ValueError as e:
        raise InvalidInputError(
            f"Arguments must be valid numbers: '{a}', '{b}'",
            {"raw_args": [a, b], "error": str(e)},
        ) from e

    # Reject NaN/inf here to fail fast at the CLI boundary
    if math.isnan(va) or math.isinf(va):
        raise InvalidInputError(
            f"Argument 'a' cannot be {a} (NaN or infinite)",
            {"raw_args": [a, b], "parsed_a": va},
        )
    if math.isnan(vb) or math.isinf(vb):
        raise InvalidInputError(
            f"Argument 'b' cannot be {b} (NaN or infinite)",
            {"raw_args": [a, b], "parsed_b": vb},
        )
    return va, vb


def build_parser() -> argparse.ArgumentParser:
    """Build and return the argument parser."""
    parser = argparse.ArgumentParser(
        prog="calc",
        description="Basic calculator with defensive programming",
        epilog="Use --verbose for detailed logging output",
        allow_abbrev=False,
    )

    parser.add_argument("--verbose", "-v", action="store_true", help="Enable verbose logging")

    subparsers = parser.add_subparsers(dest="cmd", required=True, help="Available operations")

    def op(name: str, help_text: str) -> None:
        p = subparsers.add_parser(name, help=help_text, allow_abbrev=False)
        p.add_argument("a", help="First operand (number)")
        p.add_argument("b", help="Second operand (number)")

    op("add", "Add two numbers")
    op("subtract", "Subtract second number from first")
    op("multiply", "Multiply two numbers")
    op("divide", "Divide first number by second")

    return parser


def execute_operation(operation_name: str, a: float, b: float) -> float:
    """Execute the specified operation with error handling."""
    operations: dict[str, Callable[[float, float], float]] = {
        "add": add,  # type: ignore[dict-item]
        "subtract": subtract,  # type: ignore[dict-item]
        "multiply": multiply,  # type: ignore[dict-item]
        "divide": divide,
    }
    if operation_name not in operations:
        raise InvalidInputError(
            f"Unknown operation: {operation_name}",
            {"operation": operation_name, "available": list(operations.keys())},
        )

    func = operations[operation_name]
    logger.info(f"Executing {operation_name}({a}, {b})")
    try:
        return func(a, b)
    except CalculatorError:
        raise
    except Exception as e:
        raise InvalidInputError(
            f"Operation {operation_name} failed unexpectedly",
            {"operation": operation_name, "operands": [a, b], "error": str(e)},
        ) from e


def main(argv: list[str] | None = None) -> int:
    """Main entry point with comprehensive error handling and exit codes."""
    parser = build_parser()
    try:
        args = parser.parse_args(argv)
        setup_logging(args.verbose)
        logger.debug(f"Parsed args: {args}")

        try:
            a, b = validate_operation_args(args.a, args.b)
        except InvalidInputError as e:
            print(f"Input Error: {e}", file=sys.stderr)
            if logger.isEnabledFor(logging.DEBUG):
                logger.debug(f"Input context: {getattr(e, 'context', {})}")
            return 1

        try:
            result = execute_operation(args.cmd, a, b)
        except DivisionByZeroError as e:
            msg = f"Math Error: {e}"
            if logger.isEnabledFor(logging.DEBUG):
                logger.debug(f"Division context: {getattr(e, 'context', {})}")
            print(msg, file=sys.stderr)
            return 2
        except InvalidInputError as e:
            print(f"Input Error: {e}", file=sys.stderr)
            if logger.isEnabledFor(logging.DEBUG):
                logger.debug(f"Input error context: {getattr(e, 'context', {})}")
            return 1
        except CalculatorError as e:
            print(f"Calculator Error: {e}", file=sys.stderr)
            if logger.isEnabledFor(logging.DEBUG):
                logger.debug(f"Calculator error context: {getattr(e, 'context', {})}")
            return 3

        # Format output to match test expectations
        result_f = float(result)
        if args.cmd == "divide":
            # Always show float, with .0 when integral
            if result_f.is_integer():
                print(f"{int(result_f)}.0")
            else:
                print(f"{result_f:g}")
        else:
            # For other ops, print int when integral and reasonable size
            if result_f.is_integer() and abs(result_f) < 1e15 and "." not in args.a and "." not in args.b:
                print(int(result_f))
            elif result_f.is_integer() and ("." in args.a or "." in args.b):
                print(f"{int(result_f)}.0")
            else:
                print(f"{result_f:g}")
        return 0

    except SystemExit as e:
        # argparse uses SystemExit for --help (0) and parse errors (2)
        code = e.code if isinstance(e.code, int) else 1
        if code == 0:
            return 0
        # Treat parse errors as input errors for CLI (exit code 1)
        if code == 2:
            return 1
        return 1
    except Exception as e:
        logger.error(f"Unexpected error in main: {e}", exc_info=True)
        print(f"Internal Error: {e}", file=sys.stderr)
        return 4


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
