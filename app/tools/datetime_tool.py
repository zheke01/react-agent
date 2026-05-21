"""DateTime tool for ReAct agent."""

from datetime import datetime, date
from typing import Dict, Any


class DateTimeTool:
    """Tool for handling date and time operations."""

    @staticmethod
    def get_current_date() -> str:
        """Get current date in YYYY-MM-DD format."""
        return str(date.today())

    @staticmethod
    def get_current_time() -> str:
        """Get current time in HH:MM:SS format."""
        return datetime.now().strftime("%H:%M:%S")

    @staticmethod
    def get_day_of_week() -> str:
        """Get current day of the week."""
        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        today = date.today()
        return days[today.weekday()]

    @staticmethod
    def get_current_year() -> int:
        """Get current year."""
        return date.today().year

    @staticmethod
    def get_days_until_date(target_date: str) -> int:
        """
        Calculate days until a target date (YYYY-MM-DD format).

        Args:
            target_date: Target date in YYYY-MM-DD format

        Returns:
            Number of days until the target date
        """
        try:
            target = datetime.strptime(target_date, "%Y-%m-%d").date()
            today = date.today()
            delta = target - today
            return delta.days
        except ValueError as e:
            raise ValueError(f"Invalid date format. Expected YYYY-MM-DD. Error: {e}")

    @staticmethod
    def get_days_between_dates(date1: str, date2: str) -> int:
        """
        Calculate days between two dates (YYYY-MM-DD format).

        Args:
            date1: First date in YYYY-MM-DD format
            date2: Second date in YYYY-MM-DD format

        Returns:
            Absolute number of days between the dates
        """
        try:
            d1 = datetime.strptime(date1, "%Y-%m-%d").date()
            d2 = datetime.strptime(date2, "%Y-%m-%d").date()
            delta = abs(d2 - d1)
            return delta.days
        except ValueError as e:
            raise ValueError(f"Invalid date format. Expected YYYY-MM-DD. Error: {e}")

    @staticmethod
    def execute(operation: str, **kwargs) -> str:
        """
        Execute a datetime operation.

        Args:
            operation: Name of the operation to perform
            **kwargs: Additional arguments for the operation

        Returns:
            Result of the operation as a string
        """
        operations = {
            "get_current_date": DateTimeTool.get_current_date,
            "get_current_time": DateTimeTool.get_current_time,
            "get_day_of_week": DateTimeTool.get_day_of_week,
            "get_current_year": DateTimeTool.get_current_year,
            "get_days_until_date": DateTimeTool.get_days_until_date,
            "get_days_between_dates": DateTimeTool.get_days_between_dates,
        }

        if operation not in operations:
            raise ValueError(
                f"Unknown operation: {operation}. "
                f"Available operations: {', '.join(operations.keys())}"
            )

        try:
            result = operations[operation](**kwargs)
            return str(result)
        except TypeError as e:
            raise ValueError(f"Invalid arguments for operation {operation}: {e}")
