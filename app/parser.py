"""Parser for ReAct agent output."""

import json
import re
from typing import Dict, Any, Optional, Tuple
from enum import Enum


class StepType(Enum):
    """Types of steps in the ReAct cycle."""

    THOUGHT = "thought"
    ACTION = "action"
    OBSERVATION = "observation"
    FINAL_ANSWER = "final_answer"
    UNKNOWN = "unknown"


class ParserError(Exception):
    """Custom exception for parsing errors."""

    pass


class ReActParser:
    """Parser for ReAct agent output."""

    # Patterns for parsing different step types
    THOUGHT_PATTERN = r"(?:^|\n)\s*Thought\s*:\s*(.+?)(?=\n(?:Action|Thought|Final Answer|$))"
    ACTION_PATTERN = r"(?:^|\n)\s*Action\s*:\s*(\w+)"
    ACTION_INPUT_PATTERN = r"(?:^|\n)\s*Action Input\s*:\s*(.+?)(?=\n(?:Thought|Observation|Final Answer|$))"
    FINAL_ANSWER_PATTERN = r"(?:^|\n)\s*Final Answer\s*:\s*(.+?)$"

    @staticmethod
    def parse_thought(text: str) -> Optional[str]:
        """Extract thought from text."""
        match = re.search(ReActParser.THOUGHT_PATTERN, text, re.IGNORECASE | re.DOTALL)
        return match.group(1).strip() if match else None

    @staticmethod
    def parse_action(text: str) -> Optional[str]:
        """Extract action (tool name) from text."""
        match = re.search(ReActParser.ACTION_PATTERN, text, re.IGNORECASE)
        return match.group(1).strip().lower() if match else None

    @staticmethod
    def parse_action_input(text: str) -> Optional[Dict[str, Any]]:
        """
        Extract action input from text.

        Returns:
            Dictionary of action inputs or None
        """
        match = re.search(ReActParser.ACTION_INPUT_PATTERN, text, re.IGNORECASE | re.DOTALL)
        if not match:
            return None

        input_str = match.group(1).strip()

        # Try to parse as JSON
        try:
            # Handle various JSON-like formats
            if input_str.startswith("{"):
                return json.loads(input_str)
            else:
                # Try to create a simple dict with the value
                return {"input": input_str}
        except json.JSONDecodeError:
            # If not JSON, treat as a simple string input
            return {"input": input_str}

    @staticmethod
    def parse_final_answer(text: str) -> Optional[str]:
        """Extract final answer from text."""
        match = re.search(ReActParser.FINAL_ANSWER_PATTERN, text, re.IGNORECASE | re.DOTALL)
        return match.group(1).strip() if match else None

    @staticmethod
    def is_final_answer(text: str) -> bool:
        """Check if text contains a final answer."""
        return bool(re.search(ReActParser.FINAL_ANSWER_PATTERN, text, re.IGNORECASE))

    @staticmethod
    def parse_step(text: str) -> Tuple[StepType, Dict[str, Any]]:
        """
        Parse a complete step from ReAct output.

        Returns:
            Tuple of (StepType, data_dict)
        """
        # Check for final answer first
        if ReActParser.is_final_answer(text):
            final_answer = ReActParser.parse_final_answer(text)
            return (
                StepType.FINAL_ANSWER,
                {"answer": final_answer}
                if final_answer
                else {"answer": ""},
            )

        # Check for thought
        thought = ReActParser.parse_thought(text)
        if thought:
            # Check if there's an action in the same text
            action = ReActParser.parse_action(text)
            if action:
                action_input = ReActParser.parse_action_input(text)
                return (
                    StepType.ACTION,
                    {
                        "thought": thought,
                        "action": action,
                        "action_input": action_input or {},
                    },
                )
            else:
                return (StepType.THOUGHT, {"thought": thought})

        # If nothing recognized
        return (StepType.UNKNOWN, {"text": text})

    @staticmethod
    def validate_action_format(text: str) -> bool:
        """
        Validate that text contains properly formatted action.

        Returns:
            True if action format is valid
        """
        has_thought = bool(re.search(ReActParser.THOUGHT_PATTERN, text, re.IGNORECASE))
        has_action = bool(re.search(ReActParser.ACTION_PATTERN, text, re.IGNORECASE))
        has_input = bool(re.search(ReActParser.ACTION_INPUT_PATTERN, text, re.IGNORECASE))

        return has_action and has_input
