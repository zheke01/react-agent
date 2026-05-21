"""Safe calculator tool for ReAct agent."""

import math
import re
from typing import Union


class CalculatorError(Exception):
    """Custom exception for calculator errors."""

    pass


class Calculator:
    """Safe calculator tool that prevents arbitrary code execution."""

    # Allowed functions in expressions
    ALLOWED_FUNCTIONS = {
        "sqrt": math.sqrt,
        "abs": abs,
        "pow": pow,
        "round": round,
        "min": min,
        "max": max,
        "sum": sum,
    }

    # Allowed operators
    ALLOWED_OPERATORS = {"+", "-", "*", "/", "**", "//", "%", "(", ")"}

    @staticmethod
    def _validate_expression(expression: str) -> bool:
        """
        Validate that expression contains only allowed characters.

        Args:
            expression: Mathematical expression to validate

        Returns:
            True if expression is valid

        Raises:
            CalculatorError: If expression contains disallowed characters
        """
        # Remove spaces
        expr = expression.replace(" ", "")

        # Check for allowed characters (digits, operators, functions, parentheses, decimal point)
        allowed_chars = set("0123456789.," + "".join(ALLOWED_OPERATORS))
        for func in Calculator.ALLOWED_FUNCTIONS:
            allowed_chars.update(func)

        for char in expr:
            if char not in allowed_chars:
                raise CalculatorError(f"Expression contains disallowed character: '{char}'")

        # Check for common attack patterns
        if any(
            keyword in expr.lower()
            for keyword in ["__", "import", "exec", "eval", "compile", "open", "input"]
        ):
            raise CalculatorError("Expression contains disallowed keywords")

        return True

    @staticmethod
    def _prepare_expression(expression: str) -> str:
        """
        Prepare expression for safe evaluation.

        Args:
            expression: Mathematical expression

        Returns:
            Prepared expression
        """
        expr = expression.replace(" ", "").replace(",", ".")

        # Replace function names with safe ones
        for func_name in Calculator.ALLOWED_FUNCTIONS:
            pattern = rf"\b{func_name}\s*\("
            expr = re.sub(pattern, f"{func_name}(", expr)

        return expr

    @staticmethod
    def calculate(expression: str) -> float:
        """
        Safely calculate a mathematical expression.

        Args:
            expression: Mathematical expression (e.g., "2 + 2", "sqrt(144)", "(25 * 3) / 5")

        Returns:
            Result of the calculation

        Raises:
            CalculatorError: If expression is invalid or calculation fails
        """
        try:
            # Validate expression
            Calculator._validate_expression(expression)

            # Prepare expression
            prepared = Calculator._prepare_expression(expression)

            # Create safe namespace for evaluation
            safe_dict = {"__builtins__": {}}
            safe_dict.update(Calculator.ALLOWED_FUNCTIONS)

            # Evaluate with timeout protection (in practice, you might use signal or threading)
            result = eval(prepared, safe_dict)

            # Ensure result is a number
            if not isinstance(result, (int, float)):
                raise CalculatorError(f"Expression did not evaluate to a number: {result}")

            return float(result)

        except ZeroDivisionError:
            raise CalculatorError("Division by zero is not allowed")
        except (SyntaxError, ValueError) as e:
            raise CalculatorError(f"Invalid expression syntax: {e}")
        except Exception as e:
            raise CalculatorError(f"Calculation failed: {e}")

    @staticmethod
    def execute(expression: str) -> str:
        """
        Execute calculator operation and return result as string.

        Args:
            expression: Mathematical expression

        Returns:
            Result of the calculation as a string
        """
        try:
            result = Calculator.calculate(expression)
            # Format result nicely
            if result == int(result):
                return str(int(result))
            else:
                return f"{result:.10g}"  # Remove trailing zeros
        except CalculatorError as e:
            raise ValueError(f"Calculator error: {e}")
