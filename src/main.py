"""
Main entry point for the Voice CLI Agent application.
"""

import sys

from src.cli.app import start_app
from src.infrastructure.logger import app_logger


def main():
    """Initializes and starts the application with graceful shutdown handling."""
    app_logger.info("Starting Voice CLI Agent...")
    try:
        start_app()
    except KeyboardInterrupt:
        app_logger.info("Application terminated by user (Ctrl+C).")
        sys.exit(0)
    except Exception as e:
        app_logger.error(f"Fatal error: {str(e)}")
        sys.exit(1)
    finally:
        app_logger.info("Voice CLI Agent shut down successfully.")


if __name__ == "__main__":
    main()

