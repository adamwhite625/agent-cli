"""
Manages the active conversation session, including message history,
persistent storage, and context summarization.
"""

from typing import List, Optional

from src.domain.message import Message, Role
from src.domain.session import Session
from src.infrastructure.config import config
from src.infrastructure.logger import app_logger
from src.memory.manager import MemoryManager
from src.prompts.system_prompt import get_system_prompt


class ConversationManager:
    """
    Handles adding messages, retrieving history, preparing context for the LLM,
    and persisting conversations to SQLite via MemoryManager.
    """

    def __init__(self, memory_manager: MemoryManager = None):
        """Initializes a new conversation session with optional persistence."""
        self.session = Session()
        self.max_history = config.MAX_HISTORY_LENGTH
        self.memory = memory_manager or MemoryManager()
        self._summary: Optional[str] = None

        # Record the new session in the database
        self.memory.create_session(self.session.session_id)
        app_logger.info(f"Session started: {self.session.session_id}")

    def add_message(self, role: Role, content: str, name: str = None) -> None:
        """
        Adds a new message to the session and persists it to the database.

        Args:
            role: The role of the sender.
            content: The message content.
            name: Optional name for tool messages.
        """
        msg = Message(role=role, content=content, name=name)
        self.session.messages.append(msg)

        # Persist the message to SQLite
        self.memory.save_message(
            session_id=self.session.session_id,
            role=role.value,
            content=content,
            name=name,
        )

    def clear_history(self) -> None:
        """Clears all messages from the current session."""
        self.session.messages.clear()
        self._summary = None

    def get_history(self) -> List[Message]:
        """Returns the entire message history for the current session."""
        return self.session.messages

    def get_context_for_llm(self) -> List[dict]:
        """
        Prepares the message context to be sent to the LLM.
        Includes system prompt, optional summary of older messages,
        and the most recent history truncated to MAX_HISTORY_LENGTH.
        """
        context = []

        # Always prepend the system prompt
        system_prompt = get_system_prompt()
        context.append({"role": Role.SYSTEM.value, "content": system_prompt})

        # Include summary of older messages if available
        if self._summary:
            context.append(
                {
                    "role": Role.SYSTEM.value,
                    "content": f"[Previous conversation summary]: {self._summary}",
                }
            )

        # Only keep the last 'max_history' messages
        history_to_include = (
            self.session.messages[-self.max_history :]
            if self.max_history > 0
            else self.session.messages
        )

        for msg in history_to_include:
            context.append(msg.to_dict())

        return context

    def set_summary(self, summary: str) -> None:
        """Stores a summary of older conversation messages for context compression."""
        self._summary = summary

    def end_session(self, summary: str = "") -> None:
        """Marks the current session as ended in the database."""
        self.memory.end_session(self.session.session_id, summary)
        app_logger.info(f"Session ended: {self.session.session_id}")

    def get_recent_sessions(self, limit: int = 10) -> list[dict]:
        """Returns recent past sessions from the database."""
        return self.memory.get_recent_sessions(limit)

    def load_session_messages(self, session_id: str) -> list[dict]:
        """Loads all messages from a previous session."""
        return self.memory.get_session_messages(session_id)

    def close(self) -> None:
        """Closes the underlying database connection."""
        self.memory.close()

