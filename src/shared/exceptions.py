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
