"""
Handles built-in slash commands for the CLI.
"""
import sys
from src.cli.renderer import print_welcome, print_info
from src.conversation.manager import ConversationManager
from src.infrastructure.config import config

def handle_slash_command(command: str, conv_manager: ConversationManager) -> bool:
    """
    Processes a slash command.
    
    Args:
        command (str): The user input string starting with '/'.
        conv_manager (ConversationManager): The active conversation manager.
        
    Returns:
        bool: True if it was a valid command and handled, False otherwise.
    """
    cmd = command.strip().lower()
    
    if cmd == "/help":
        print_welcome()
        return True
    
    if cmd == "/clear":
        conv_manager.clear_history()
        print_info("Conversation history cleared.")
        return True
        
    if cmd == "/model":
        print_info(f"Current LLM Provider: {config.LLM_PROVIDER}")
        print_info(f"Current LLM Model: {config.LLM_MODEL}")
        return True
        
    if cmd in ("/exit", "/quit"):
        print_info("Goodbye! Shutting down gracefully...")
        sys.exit(0)
        
    print_info(f"Unknown command: {command}. Type /help for available commands.")
    return True
