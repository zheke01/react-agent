"""Configuration for ReAct agent."""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config:
    """Configuration class for the ReAct agent."""

    # API Configuration
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4")

    # Agent Configuration
    MAX_ITERATIONS = int(os.getenv("MAX_ITERATIONS", "8"))
    VERBOSE = os.getenv("VERBOSE", "true").lower() in ("true", "1", "yes")

    # Timeouts
    REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "30"))

    @classmethod
    def validate(cls) -> bool:
        """
        Validate configuration.

        Returns:
            True if configuration is valid
        """
        if not cls.OPENAI_API_KEY:
            print("Warning: OPENAI_API_KEY is not set")
            return False
        return True
