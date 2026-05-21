"""Tests for DateTime tool."""

import pytest
import sys
import os
from datetime import datetime, date, timedelta

# Add app directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.tools.datetime_tool import DateTimeTool


class TestDateTimeTool:
    """Test cases for DateTimeTool."""

    def test_get_current_date(self):
        """Test getting current date."""
        result = DateTimeTool.get_current_date()
        today = str(date.today())
        assert result == today
        # Verify format
        assert len(result) == 10
        assert result[4] == "-"
        assert result[7] == "-"

    def test_get_current_time(self):
        """Test getting current time."""
        result = DateTimeTool.get_current_time()
        # Verify format HH:MM:SS
        assert len(result) == 8
        assert result[2] == ":"
        assert result[5] == ":"

    def test_get_day_of_week(self):
        """Test getting day of week."""
        result = DateTimeTool.get_day_of_week()
        valid_days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        assert result in valid_days

    def test_get_current_year(self):
        """Test getting current year."""
        result = DateTimeTool.get_current_year()
        current_year = date.today().year
        assert result == current_year
        assert isinstance(result, int)

    def test_get_days_until_date_future(self):
        """Test getting days until a future date."""
        future_date = (date.today() + timedelta(days=10)).strftime("%Y-%m-%d")
        result = DateTimeTool.get_days_until_date(future_date)
        assert result == 10

    def test_get_days_until_date_past(self):
        """Test getting days until a past date (negative)."""
        past_date = (date.today() - timedelta(days=5)).strftime("%Y-%m-%d")
        result = DateTimeTool.get_days_until_date(past_date)
        assert result == -5

    def test_get_days_until_date_today(self):
        """Test getting days until today (should be 0)."""
        today = date.today().strftime("%Y-%m-%d")
        result = DateTimeTool.get_days_until_date(today)
        assert result == 0

    def test_get_days_until_date_invalid_format(self):
        """Test invalid date format."""
        with pytest.raises(ValueError, match="Invalid date format"):
            DateTimeTool.get_days_until_date("2024/01/01")

    def test_get_days_between_dates(self):
        """Test getting days between two dates."""
        date1 = "2024-01-01"
        date2 = "2024-01-11"
        result = DateTimeTool.get_days_between_dates(date1, date2)
        assert result == 10

    def test_get_days_between_dates_same_date(self):
        """Test days between same date."""
        date1 = "2024-01-01"
        result = DateTimeTool.get_days_between_dates(date1, date1)
        assert result == 0

    def test_get_days_between_dates_reversed(self):
        """Test days between dates in reversed order (absolute value)."""
        date1 = "2024-01-11"
        date2 = "2024-01-01"
        result = DateTimeTool.get_days_between_dates(date1, date2)
        assert result == 10

    def test_get_days_between_dates_invalid_format(self):
        """Test invalid date format in days between."""
        with pytest.raises(ValueError, match="Invalid date format"):
            DateTimeTool.get_days_between_dates("01-01-2024", "2024-01-11")

    def test_execute_method(self):
        """Test the execute method."""
        result = DateTimeTool.execute("get_current_date")
        assert len(result) == 10

        result = DateTimeTool.execute("get_day_of_week")
        valid_days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        assert result in valid_days

    def test_execute_with_kwargs(self):
        """Test execute method with kwargs."""
        today = date.today().strftime("%Y-%m-%d")
        result = DateTimeTool.execute("get_days_until_date", target_date=today)
        assert result == "0"

    def test_execute_unknown_operation(self):
        """Test execute with unknown operation."""
        with pytest.raises(ValueError, match="Unknown operation"):
            DateTimeTool.execute("unknown_operation")

    def test_days_until_new_year(self):
        """Test calculating days until next New Year."""
        current_year = date.today().year
        new_year = f"{current_year + 1}-01-01"
        days = DateTimeTool.get_days_until_date(new_year)
        # Should be positive
        assert days > 0
        # Should be less than 365
        assert days <= 365
