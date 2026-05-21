"""ReAct Agent implementation."""

from typing import List, Dict, Any, Tuple, Optional
from dataclasses import dataclass
from datetime import datetime

from app.parser import ReActParser, StepType
from app.prompts import get_system_prompt, get_user_instruction
from app.tools.calculator import Calculator, CalculatorError
from app.tools.datetime_tool import DateTimeTool
from app.utils.config import Config


@dataclass
class Message:
    """Message in conversation history."""

    role: str  # "user", "assistant", "system"
    content: str


class ToolExecutionError(Exception):
    """Exception for tool execution errors."""

    pass


class AgentError(Exception):
    """Exception for agent errors."""

    pass


class ReActAgent:
    """ReAct Agent that solves problems step by step."""

    def __init__(self, verbose: bool = True):
        """
        Initialize ReAct agent.

        Args:
            verbose: Whether to print debug information
        """
        self.verbose = verbose
        self.conversation_history: List[Message] = []
        self.max_iterations = Config.MAX_ITERATIONS
        self.tools = {
            "calculator": self._execute_calculator,
            "get_current_date": self._execute_get_current_date,
            "get_current_time": self._execute_get_current_time,
            "get_day_of_week": self._execute_get_day_of_week,
            "get_current_year": self._execute_get_current_year,
            "get_days_until_date": self._execute_get_days_until_date,
            "get_days_between_dates": self._execute_get_days_between_dates,
        }

    def _log(self, message: str):
        """Log message if verbose mode is enabled."""
        if self.verbose:
            print(f"[Agent] {message}")

    def _execute_calculator(self, **kwargs) -> str:
        """Execute calculator tool."""
        expression = kwargs.get("input") or kwargs.get("expression", "")
        if not expression:
            raise ToolExecutionError("Calculator requires 'input' or 'expression' parameter")

        try:
            result = Calculator.execute(expression)
            return result
        except ValueError as e:
            raise ToolExecutionError(f"Calculator error: {e}")

    def _execute_get_current_date(self, **kwargs) -> str:
        """Execute get_current_date tool."""
        return DateTimeTool.get_current_date()

    def _execute_get_current_time(self, **kwargs) -> str:
        """Execute get_current_time tool."""
        return DateTimeTool.get_current_time()

    def _execute_get_day_of_week(self, **kwargs) -> str:
        """Execute get_day_of_week tool."""
        return DateTimeTool.get_day_of_week()

    def _execute_get_current_year(self, **kwargs) -> str:
        """Execute get_current_year tool."""
        return str(DateTimeTool.get_current_year())

    def _execute_get_days_until_date(self, **kwargs) -> str:
        """Execute get_days_until_date tool."""
        target_date = kwargs.get("input") or kwargs.get("date", "")
        if not target_date:
            raise ToolExecutionError("get_days_until_date requires 'input' or 'date' parameter")

        try:
            result = DateTimeTool.get_days_until_date(target_date)
            return str(result)
        except ValueError as e:
            raise ToolExecutionError(f"DateTime error: {e}")

    def _execute_get_days_between_dates(self, **kwargs) -> str:
        """Execute get_days_between_dates tool."""
        dates_str = kwargs.get("input") or kwargs.get("dates", "")
        if not dates_str:
            raise ToolExecutionError(
                "get_days_between_dates requires 'input' or 'dates' parameter"
            )

        try:
            parts = dates_str.split(",")
            if len(parts) != 2:
                raise ToolExecutionError(
                    "get_days_between_dates requires two dates separated by comma"
                )
            result = DateTimeTool.get_days_between_dates(parts[0].strip(), parts[1].strip())
            return str(result)
        except ValueError as e:
            raise ToolExecutionError(f"DateTime error: {e}")

    def _execute_tool(self, tool_name: str, tool_input: Dict[str, Any]) -> str:
        """
        Execute a tool.

        Args:
            tool_name: Name of the tool
            tool_input: Input for the tool

        Returns:
            Tool output as string
        """
        if tool_name not in self.tools:
            raise ToolExecutionError(f"Unknown tool: {tool_name}. Available tools: {list(self.tools.keys())}")

        try:
            result = self.tools[tool_name](**tool_input)
            self._log(f"Tool '{tool_name}' returned: {result}")
            return result
        except ToolExecutionError as e:
            raise
        except Exception as e:
            raise ToolExecutionError(f"Error executing tool '{tool_name}': {e}")

    def _make_api_call(self, messages: List[Dict[str, str]]) -> str:
        """
        Make API call to the language model.

        Args:
            messages: List of messages for the model

        Returns:
            Model's response
        """
        try:
            from openai import OpenAI

            client = OpenAI(api_key=Config.OPENAI_API_KEY, timeout=Config.REQUEST_TIMEOUT)

            response = client.chat.completions.create(
                model=Config.OPENAI_MODEL,
                messages=messages,
                temperature=0.7,
                max_tokens=2000,
            )

            return response.choices[0].message.content
        except ImportError:
            raise AgentError("OpenAI library not installed. Install with: pip install openai")
        except Exception as e:
            raise AgentError(f"API call failed: {e}")

    def run(self, question: str) -> str:
        """
        Run the agent to answer a question.

        Args:
            question: User's question

        Returns:
            Final answer from the agent
        """
        self._log(f"Starting agent for question: {question}")

        # Build message history
        messages = [
            {"role": "system", "content": get_system_prompt()},
            {"role": "user", "content": get_user_instruction(question)},
        ]

        iteration = 0
        max_iterations = self.max_iterations

        while iteration < max_iterations:
            iteration += 1
            self._log(f"--- Iteration {iteration} ---")

            try:
                # Call the model
                self._log("Calling language model...")
                response = self._make_api_call(messages)
                self._log(f"Model response:\n{response}\n")

                # Parse the response
                step_type, step_data = ReActParser.parse_step(response)

                if step_type == StepType.FINAL_ANSWER:
                    final_answer = step_data.get("answer", "")
                    self._log(f"Agent reached final answer: {final_answer}")
                    return final_answer

                elif step_type == StepType.ACTION:
                    thought = step_data.get("thought", "")
                    action = step_data.get("action", "")
                    action_input = step_data.get("action_input", {})

                    self._log(f"Thought: {thought}")
                    self._log(f"Action: {action}")
                    self._log(f"Action Input: {action_input}")

                    # Execute tool
                    try:
                        observation = self._execute_tool(action, action_input)
                    except ToolExecutionError as e:
                        self._log(f"Tool error: {e}")
                        observation = f"Error: {e}"

                    # Add assistant's response and observation to history
                    messages.append({"role": "assistant", "content": response})
                    messages.append(
                        {"role": "user", "content": f"Observation: {observation}"}
                    )

                elif step_type == StepType.THOUGHT:
                    # Just a thought, add to messages and continue
                    messages.append({"role": "assistant", "content": response})
                    messages.append({"role": "user", "content": "Please continue."})

                else:
                    # Unknown format
                    self._log(f"Unknown response format: {response}")
                    messages.append({"role": "assistant", "content": response})
                    messages.append(
                        {
                            "role": "user",
                            "content": "Please respond using the format: Thought: ...\nAction: ...\nAction Input: ... or Final Answer: ...",
                        }
                    )

            except AgentError as e:
                self._log(f"Agent error: {e}")
                raise

        # Max iterations reached
        raise AgentError(
            f"Agent reached maximum iterations ({max_iterations}) without finding a final answer"
        )

    def reset(self):
        """Reset agent state."""
        self.conversation_history = []
        self._log("Agent state reset")
