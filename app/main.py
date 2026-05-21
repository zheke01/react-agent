"""Main entry point for ReAct Agent CLI."""

import sys
import os

# Add the project root to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.agent import ReActAgent, AgentError
from app.utils.config import Config


def main():
    """Main function for CLI."""
    print("=" * 60)
    print("Autonomous ReAct Agent with Tools")
    print("=" * 60)

    # Validate configuration
    if not Config.OPENAI_API_KEY:
        print(
            "\nError: OPENAI_API_KEY not found in environment variables."
        )
        print("Please set your OpenAI API key:")
        print("  - Create a .env file in the project root")
        print("  - Add: OPENAI_API_KEY=your_api_key_here")
        print("  - Or set environment variable: export OPENAI_API_KEY=your_api_key_here")
        sys.exit(1)

    # Create agent
    agent = ReActAgent(verbose=Config.VERBOSE)

    print("\nAvailable Tools:")
    print("  1. calculator - Perform mathematical calculations")
    print("  2. get_current_date - Get today's date")
    print("  3. get_current_time - Get current time")
    print("  4. get_day_of_week - Get day of week")
    print("  5. get_current_year - Get current year")
    print("  6. get_days_until_date - Days until a date")
    print("  7. get_days_between_dates - Days between two dates")

    print("\nExample questions:")
    print("  - 'What is today's day of the week?'")
    print("  - 'Calculate 17 * 29'")
    print("  - 'How many days until New Year 2027 and what is the square root of that?'")

    print("\n" + "=" * 60)

    while True:
        try:
            # Get user input
            print()
            user_input = input("Ask a question (or 'quit' to exit): ").strip()

            if user_input.lower() in ("quit", "exit", "q"):
                print("Goodbye!")
                break

            if not user_input:
                print("Please enter a question.")
                continue

            # Run agent
            print("\n" + "-" * 60)
            try:
                result = agent.run(user_input)
                print("\n" + "=" * 60)
                print(f"Final Answer: {result}")
                print("=" * 60)
            except AgentError as e:
                print(f"\nError: {e}")

        except KeyboardInterrupt:
            print("\n\nInterrupted by user. Goodbye!")
            break
        except Exception as e:
            print(f"\nUnexpected error: {e}")
            if Config.VERBOSE:
                import traceback

                traceback.print_exc()


if __name__ == "__main__":
    main()
