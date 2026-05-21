# Autonomous ReAct Agent with Tools

A Python application implementing the ReAct (Reason + Act) pattern, enabling a language model to autonomously solve problems through iterative thinking and tool usage.

## Overview

This project demonstrates an autonomous agent that follows the ReAct reasoning cycle:

```
Thought → Action → Observation → Thought → ... → Final Answer
```

The agent uses language models (OpenAI API) to reason about problems and autonomously invokes tools to gather information and perform calculations. It stops when it has sufficient information to provide a final answer.

## Features

- **ReAct Pattern Implementation**: Iterative cycle of thought, action, and observation
- **Safe Tool Execution**: Sandboxed calculator and datetime tools
- **Extensible Architecture**: Easy to add new tools
- **Error Handling**: Robust error handling for invalid inputs and failed tool calls
- **CLI Interface**: Interactive command-line interface for user queries
- **Comprehensive Tests**: Unit tests for all tools and parser

## Quick Start

### Prerequisites

- Python 3.11+
- OpenAI API key ([get one here](https://platform.openai.com/api-keys))

### Installation

1. **Clone the repository** (or download the code):
   ```bash
   cd react-agent
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment**:
   - **Windows**:
     ```bash
     venv\Scripts\activate
     ```
   - **macOS/Linux**:
     ```bash
     source venv/bin/activate
     ```

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

5. **Configure your OpenAI API key**:
   - Copy the example environment file:
     ```bash
     cp .env.example .env
     ```
   - Edit `.env` and add your OpenAI API key:
     ```
     OPENAI_API_KEY=your_api_key_here
     ```

### Usage

Run the agent:

```bash
python app/main.py
```

### Example Questions

Try asking the agent questions like:

- "What is today's day of the week?"
- "Calculate 17 * 29"
- "How many days until New Year 2027?"
- "What is today's date and what is the square root of the day number?"
- "How many days until 2025-12-25 and what is the square root of that number?"

The agent will:
1. Analyze your question
2. Decide which tools are needed
3. Execute the tools
4. Process the results
5. Provide a clear, user-friendly final answer

## Architecture

### Project Structure

```
react-agent/
├── app/
│   ├── __init__.py
│   ├── main.py                 # CLI entry point
│   ├── agent.py                # Core ReAct agent logic
│   ├── parser.py               # Parses model output
│   ├── prompts.py              # System prompts and instructions
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── calculator.py       # Safe mathematical calculator
│   │   └── datetime_tool.py    # Date/time operations
│   └── utils/
│       ├── __init__.py
│       └── config.py           # Configuration management
├── tests/
│   ├── __init__.py
│   ├── test_calculator.py      # Calculator tests
│   ├── test_datetime_tool.py   # DateTime tool tests
│   └── test_parser.py          # Parser tests
├── .env.example                # Example environment configuration
├── requirements.txt            # Python dependencies
├── .gitignore                  # Git ignore rules
└── README.md                   # This file
```

### Module Descriptions

#### `agent.py` - Core Agent Logic

The `ReActAgent` class implements the main reasoning loop:

- Sends user questions to the language model
- Parses model responses for thoughts, actions, and final answers
- Executes requested tools
- Feeds observations back into the conversation
- Continues until a final answer is reached or max iterations exceeded

Key methods:
- `run(question)`: Main entry point - runs the agent for a user question
- `_execute_tool()`: Safely executes tools and handles errors
- `_make_api_call()`: Communicates with OpenAI API

#### `parser.py` - Output Parser

The `ReActParser` class parses language model responses:

- Extracts `Thought`, `Action`, `Action Input` from model output
- Identifies `Final Answer` responses
- Validates action format
- Handles various input formats (JSON and plain text)

Key methods:
- `parse_step()`: Parses a complete step and returns its type
- `parse_thought()`, `parse_action()`, `parse_action_input()`: Component parsers
- `is_final_answer()`: Detects when agent has reached a conclusion

#### `tools/calculator.py` - Safe Calculator

The `Calculator` class provides safe mathematical operations:

- **Supported operations**: +, -, *, /, **, //, %, sqrt, abs, pow, min, max, sum
- **Security**: Sandboxed evaluation - prevents code injection
- **Error handling**: Division by zero, syntax errors, invalid expressions

Example usage:
```python
Calculator.calculate("2 + 2")           # → 4.0
Calculator.calculate("sqrt(144)")       # → 12.0
Calculator.calculate("(25 * 3) / 5")    # → 15.0
```

#### `tools/datetime_tool.py` - DateTime Operations

The `DateTimeTool` class provides date/time information:

- Get current date, time, day of week, year
- Calculate days until a specific date
- Calculate days between two dates

Example usage:
```python
DateTimeTool.get_current_date()         # → "2024-05-21"
DateTimeTool.get_day_of_week()          # → "Tuesday"
DateTimeTool.get_days_until_date("2024-12-31")  # → 225
```

#### `prompts.py` - System Instructions

Contains the ReAct system prompt that tells the model:
- How to think step by step
- What format to use for actions
- Available tools and their purposes
- When to provide final answers

#### `utils/config.py` - Configuration

Manages environment variables:
- `OPENAI_API_KEY`: Your OpenAI API key
- `OPENAI_MODEL`: Model to use (default: gpt-4)
- `MAX_ITERATIONS`: Maximum agent cycles (default: 8)
- `VERBOSE`: Enable debug logging (default: true)

## Running Tests

Run all tests:
```bash
pytest
```

Run specific test file:
```bash
pytest tests/test_calculator.py
```

Run with verbose output:
```bash
pytest -v
```

Run with coverage:
```bash
pytest --cov=app tests/
```

## Tool Descriptions

### 1. Calculator

Performs mathematical calculations safely.

**Supported operations**:
- Arithmetic: addition, subtraction, multiplication, division
- Exponents: `2 ** 3` (power), `//` (integer division), `%` (modulo)
- Functions: `sqrt()`, `abs()`, `pow()`, `min()`, `max()`, `sum()`, `round()`

**Examples**:
- `"2 + 2"` → `4`
- `"sqrt(144)"` → `12`
- `"(25 * 3) / 5"` → `15`
- `"2 ** 10"` → `1024`

### 2. DateTime Tool

Retrieves date/time information and performs date calculations.

**Available operations**:
- `get_current_date`: Returns today's date (YYYY-MM-DD format)
- `get_current_time`: Returns current time (HH:MM:SS format)
- `get_day_of_week`: Returns name of current day
- `get_current_year`: Returns current year
- `get_days_until_date`: Days from today to a target date
- `get_days_between_dates`: Days between two dates

**Examples**:
- `get_current_date()` → `"2024-05-21"`
- `get_day_of_week()` → `"Tuesday"`
- `get_days_until_date("2024-12-31")` → `225`
- `get_days_between_dates("2024-01-01", "2024-01-11")` → `10`

## Complex Example Walkthrough

**User Question**: "How many days until New Year 2027 and what is the square root of that number?"

**Agent Cycle**:

1. **Iteration 1**:
   - Thought: "I need to calculate days until New Year 2027, then find its square root"
   - Action: `get_days_until_date`
   - Action Input: `{"input": "2027-01-01"}`
   - Observation: `"222"` (example result)

2. **Iteration 2**:
   - Thought: "Now I need to calculate the square root of 222"
   - Action: `calculator`
   - Action Input: `{"input": "sqrt(222)"}`
   - Observation: `"14.9"` (example result)

3. **Iteration 3**:
   - Final Answer: "There are 222 days until New Year 2027. The square root of 222 is approximately 14.9."

## Error Handling

The agent handles various error scenarios:

- **Invalid tool name**: Returns error message, continues with clarification
- **Division by zero**: Calculator raises error, operation fails gracefully
- **Invalid date format**: DateTime tool rejects and explains correct format
- **API errors**: Network issues are caught and reported
- **Max iterations**: If agent exceeds max cycles, stops with error message
- **Invalid response format**: Requests model to use correct format

## Configuration Options

Edit `.env` file to customize:

```bash
# API Configuration
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4              # or gpt-3.5-turbo, etc.

# Agent Configuration
MAX_ITERATIONS=8                # Max reasoning cycles
VERBOSE=true                    # Enable/disable debug output

# Request Configuration
REQUEST_TIMEOUT=30              # API request timeout in seconds
```

## Extending the Agent

To add a new tool:

1. **Create a tool class** in `app/tools/`:
   ```python
   class MyTool:
       @staticmethod
       def my_operation(**kwargs):
           # Implementation
           return result
   ```

2. **Register in `agent.py`**:
   ```python
   self.tools = {
       ...
       "my_tool_name": self._execute_my_tool,
   }
   ```

3. **Add execution method**:
   ```python
   def _execute_my_tool(self, **kwargs):
       # Handle and execute
       return MyTool.my_operation(**kwargs)
   ```

4. **Update system prompt** in `prompts.py` to describe the new tool

5. **Add tests** in `tests/` directory

## Limitations

- **Max 8 iterations per question** (configurable): Prevents infinite loops
- **Text-based tools only**: No file I/O or system commands
- **OpenAI API dependency**: Requires valid API key and internet connection
- **Model-dependent**: Response quality depends on model chosen
- **No persistent memory**: Conversation history lost between runs

## Troubleshooting

### "OPENAI_API_KEY not found"

**Solution**: 
```bash
cp .env.example .env
# Edit .env and add your API key
```

### "Unknown model" error

**Solution**: Update `OPENAI_MODEL` in `.env` to a valid model name (e.g., `gpt-4`, `gpt-3.5-turbo`)

### Agent exceeds max iterations

**Solution**: 
- Increase `MAX_ITERATIONS` in `.env`
- Ask simpler questions
- Check that tools are responding correctly

### Tests fail

**Solution**:
```bash
pip install -r requirements.txt
pytest -v
```

## Performance Tips

1. **Use smaller models for testing**: Set `OPENAI_MODEL=gpt-3.5-turbo` for faster responses
2. **Reduce MAX_ITERATIONS** if cost is a concern
3. **Batch related questions** to amortize API calls
4. **Enable caching** if running repeated queries

## Contributing

To improve this project:

1. Add more tools for new capabilities
2. Improve error handling
3. Add more test cases
4. Optimize performance
5. Enhance the parser for edge cases

## License

This project is provided as-is for educational and research purposes.

## References

- **ReAct Paper**: [Reason + Act: Towards Reasoning Language Models](https://arxiv.org/abs/2210.03629)
- **OpenAI API**: [https://platform.openai.com/docs/](https://platform.openai.com/docs/)
- **Python**: [https://www.python.org/](https://www.python.org/)

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review test files for usage examples
3. Check agent logs with `VERBOSE=true`
4. Review OpenAI API documentation for API-related issues
