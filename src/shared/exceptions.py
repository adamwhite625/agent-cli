"""
Defines custom exceptions used throughout the application.
"""


class VoiceCLIError(Exception):
    """Base exception class for the application."""

    pass


class ConfigurationError(VoiceCLIError):
    """Raised when application configuration is missing or invalid."""

    pass


class LLMConnectionError(VoiceCLIError):
    """Raised when connection to the LLM provider fails."""

    pass


class ToolExecutionError(VoiceCLIError):
    """Raised when a tool execution fails unexpectedly."""

    pass


class ToolTimeoutError(VoiceCLIError):
    """Raised when a tool execution exceeds the allowed time limit."""

    pass
