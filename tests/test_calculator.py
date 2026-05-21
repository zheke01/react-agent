"""Tests for Calculator tool."""

import pytest
import sys
import os

# Add app directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.tools.calculator import Calculator, CalculatorError


class TestCalculator:
    """Test cases for Calculator tool."""

    def test_addition(self):
        """Test addition."""
        assert Calculator.calculate("2 + 2") == 4.0
        assert Calculator.calculate("10 + 5") == 15.0

    def test_subtraction(self):
        """Test subtraction."""
        assert Calculator.calculate("10 - 3") == 7.0
        assert Calculator.calculate("5 - 10") == -5.0

    def test_multiplication(self):
        """Test multiplication."""
        assert Calculator.calculate("3 * 4") == 12.0
        assert Calculator.calculate("17 * 29") == 493.0

    def test_division(self):
        """Test division."""
        assert Calculator.calculate("10 / 2") == 5.0
        assert Calculator.calculate("15 / 3") == 5.0

    def test_power(self):
        """Test power operation."""
        assert Calculator.calculate("2 ** 3") == 8.0
        assert Calculator.calculate("5 ** 2") == 25.0

    def test_sqrt(self):
        """Test square root."""
        assert Calculator.calculate("sqrt(144)") == 12.0
        assert Calculator.calculate("sqrt(4)") == 2.0

    def test_complex_expression(self):
        """Test complex expressions."""
        assert Calculator.calculate("(25 * 3) / 5") == 15.0
        assert Calculator.calculate("2 + 3 * 4") == 14.0

    def test_division_by_zero(self):
        """Test division by zero raises error."""
        with pytest.raises(CalculatorError, match="Division by zero"):
            Calculator.calculate("10 / 0")

    def test_invalid_expression(self):
        """Test invalid expression raises error."""
        with pytest.raises(CalculatorError):
            Calculator.calculate("2 ++ 2")

    def test_disallowed_character(self):
        """Test that disallowed characters are rejected."""
        with pytest.raises(CalculatorError, match="disallowed character"):
            Calculator.calculate("__import__('os')")

    def test_disallowed_keyword(self):
        """Test that disallowed keywords are rejected."""
        with pytest.raises(CalculatorError, match="disallowed keyword"):
            Calculator.calculate("import os; 2 + 2")

    def test_execute_method(self):
        """Test the execute method."""
        assert Calculator.execute("5 + 5") == "10"
        assert Calculator.execute("sqrt(9)") == "3"

    def test_spaces_in_expression(self):
        """Test that spaces are handled correctly."""
        assert Calculator.calculate("2 + 2") == 4.0
        assert Calculator.calculate("   2   +   2   ") == 4.0

    def test_abs_function(self):
        """Test absolute value function."""
        assert Calculator.calculate("abs(-5)") == 5.0
        assert Calculator.calculate("abs(5)") == 5.0

    def test_min_max_functions(self):
        """Test min and max functions."""
        assert Calculator.calculate("min(5, 3, 8)") == 3.0
        assert Calculator.calculate("max(5, 3, 8)") == 8.0

    def test_decimal_numbers(self):
        """Test decimal number handling."""
        result = Calculator.calculate("1.5 + 2.5")
        assert result == 4.0

    def test_negative_numbers(self):
        """Test negative numbers."""
        assert Calculator.calculate("-5 + 10") == 5.0
        assert Calculator.calculate("-10 * -2") == 20.0
