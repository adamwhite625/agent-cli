"""
Unit tests for the conversation management module.
"""
from src.conversation.manager import ConversationManager
from src.domain.message import Role
from src.prompts.system_prompt import get_system_prompt
from src.infrastructure.config import config

def test_add_and_retrieve_message():
    """Verifies that messages can be added and correctly retrieved."""
    manager = ConversationManager()
    manager.add_message(Role.USER, "Hello")
    
    history = manager.get_history()
    assert len(history) == 1
    assert history[0].role == Role.USER
    assert history[0].content == "Hello"

def test_clear_history():
    """Verifies that the clear_history method removes all messages."""
    manager = ConversationManager()
    manager.add_message(Role.USER, "Message 1")
    manager.clear_history()
    
    assert len(manager.get_history()) == 0

def test_get_context_for_llm_truncation():
    """Verifies that get_context_for_llm truncates history according to config."""
    manager = ConversationManager()
    
    # Temporarily override max_history for testing
    original_max = manager.max_history
    manager.max_history = 2
    
    manager.add_message(Role.USER, "Msg 1")
    manager.add_message(Role.ASSISTANT, "Msg 2")
    manager.add_message(Role.USER, "Msg 3")
    
    context = manager.get_context_for_llm()
    
    # Expected: 1 System prompt + 2 latest messages = 3 total messages
    assert len(context) == 3
    assert context[0]["role"] == "system"
    assert context[1]["content"] == "Msg 2"
    assert context[2]["content"] == "Msg 3"
    
    # Restore original
    manager.max_history = original_max
