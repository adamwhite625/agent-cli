"""
Manages the active conversation session, including message history and context limits.
"""
from typing import List
from src.domain.message import Message, Role
from src.domain.session import Session
from src.infrastructure.config import config
from src.prompts.system_prompt import get_system_prompt

class ConversationManager:
    """
    Handles adding messages, retrieving history, and preparing context for the LLM.
    """
    
    def __init__(self):
        """Initializes a new conversation session."""
        self.session = Session()
        self.max_history = config.MAX_HISTORY_LENGTH
        
    def add_message(self, role: Role, content: str, name: str = None) -> None:
        """
        Adds a new message to the current session history.
        
        Args:
            role (Role): The role of the sender.
            content (str): The message content.
            name (str, optional): The name associated with the message (e.g., tool name).
        """
        msg = Message(role=role, content=content, name=name)
        self.session.messages.append(msg)
        
    def clear_history(self) -> None:
        """Clears all messages from the current session."""
        self.session.messages.clear()
        
    def get_history(self) -> List[Message]:
        """
        Returns the entire message history.
        
        Returns:
            List[Message]: The list of messages in the session.
        """
        return self.session.messages
        
    def get_context_for_llm(self) -> List[dict]:
        """
        Prepares the message context to be sent to the LLM.
        Includes the system prompt and truncates history if it exceeds MAX_HISTORY_LENGTH.
        
        Returns:
            List[dict]: Formatted messages ready for the LLM API.
        """
        context = []
        
        # Always prepend the system prompt
        system_prompt = get_system_prompt()
        context.append({"role": Role.SYSTEM.value, "content": system_prompt})
        
        # Only keep the last 'max_history' messages
        history_to_include = self.session.messages[-self.max_history:] if self.max_history > 0 else self.session.messages
        
        for msg in history_to_include:
            context.append(msg.to_dict())
            
        return context
