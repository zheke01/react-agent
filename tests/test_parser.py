"""Tests for ReAct Parser."""

import pytest
import sys
import os

# Add app directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.parser import ReActParser, StepType


class TestReActParser:
    """Test cases for ReActParser."""

    def test_parse_thought(self):
        """Test parsing thought."""
        text = "Thought: I need to calculate the sum of 5 and 3"
        result = ReActParser.parse_thought(text)
        assert result == "I need to calculate the sum of 5 and 3"

    def test_parse_action(self):
        """Test parsing action."""
        text = "Action: calculator"
        result = ReActParser.parse_action(text)
        assert result == "calculator"

    def test_parse_action_case_insensitive(self):
        """Test parsing action is case insensitive."""
        text = "ACTION: Calculator"
        result = ReActParser.parse_action(text)
        assert result == "calculator"

    def test_parse_action_input_json(self):
        """Test parsing action input as JSON."""
        text = 'Action Input: {"input": "2 + 2"}'
        result = ReActParser.parse_action_input(text)
        assert result == {"input": "2 + 2"}

    def test_parse_action_input_simple_string(self):
        """Test parsing action input as simple string."""
        text = "Action Input: 2 + 2"
        result = ReActParser.parse_action_input(text)
        assert result == {"input": "2 + 2"}

    def test_parse_final_answer(self):
        """Test parsing final answer."""
        text = "Final Answer: The result is 42"
        result = ReActParser.parse_final_answer(text)
        assert result == "The result is 42"

    def test_is_final_answer(self):
        """Test checking if text contains final answer."""
        assert ReActParser.is_final_answer("Final Answer: 42") is True
        assert ReActParser.is_final_answer("Just a thought") is False

    def test_parse_step_final_answer(self):
        """Test parsing complete final answer step."""
        text = "Final Answer: The answer is 42"
        step_type, data = ReActParser.parse_step(text)
        assert step_type == StepType.FINAL_ANSWER
        assert data["answer"] == "The answer is 42"

    def test_parse_step_action(self):
        """Test parsing complete action step."""
        text = """Thought: I need to calculate 5 + 3
Action: calculator
Action Input: 5 + 3"""
        step_type, data = ReActParser.parse_step(text)
        assert step_type == StepType.ACTION
        assert data["action"] == "calculator"
        assert data["action_input"] == {"input": "5 + 3"}

    def test_parse_step_thought_only(self):
        """Test parsing thought only."""
        text = "Thought: I need to think about this"
        step_type, data = ReActParser.parse_step(text)
        assert step_type == StepType.THOUGHT
        assert data["thought"] == "I need to think about this"

    def test_parse_step_unknown(self):
        """Test parsing unknown step."""
        text = "This is just random text"
        step_type, data = ReActParser.parse_step(text)
        assert step_type == StepType.UNKNOWN

    def test_validate_action_format_valid(self):
        """Test validating valid action format."""
        text = """Thought: I need to get the date
Action: get_current_date
Action Input: {}"""
        assert ReActParser.validate_action_format(text) is True

    def test_validate_action_format_missing_input(self):
        """Test validating action without input."""
        text = """Thought: I need to calculate
Action: calculator"""
        assert ReActParser.validate_action_format(text) is False

    def test_parse_complex_response(self):
        """Test parsing complex model response."""
        response = """I need to determine what day of the week it is today.

Thought: I should use the get_day_of_week tool to find out.
Action: get_day_of_week
Action Input: {}"""

        step_type, data = ReActParser.parse_step(response)
        assert step_type == StepType.ACTION
        assert data["action"] == "get_day_of_week"

    def test_parse_multiline_thought(self):
        """Test parsing multiline thought."""
        text = """Thought: Let me break this down:
1. First, I need to get the current date
2. Then, I need to calculate days until New Year
3. Finally, calculate the square root

Action: get_current_date
Action Input: {}"""

        step_type, data = ReActParser.parse_step(text)
        assert step_type == StepType.ACTION
        assert "break this down" in data["thought"]

    def test_parse_action_input_with_special_chars(self):
        """Test parsing action input with special characters."""
        text = 'Action Input: {"date": "2024-12-31"}'
        result = ReActParser.parse_action_input(text)
        assert result["date"] == "2024-12-31"

    def test_parse_final_answer_multiline(self):
        """Test parsing multiline final answer."""
        text = """Final Answer: To answer your question:
- The current date is 2024-05-21
- That day is a Tuesday
- We are 225 days away from New Year"""
        result = ReActParser.parse_final_answer(text)
        assert "current date" in result
        assert "Tuesday" in result
