"""
Defines the Message entity representing a single chat interaction.
"""

from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class Role(str, Enum):
    """Enumeration of possible message roles."""

    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"
    TOOL = "tool"


class Message(BaseModel):
    """
    Represents a single message in a conversation.
    """

    role: Role = Field(..., description="The role of the message sender.")
    content: str = Field(..., description="The text content of the message.")
    name: Optional[str] = Field(None, description="Optional name for tool calls.")

    def to_dict(self) -> dict:
        """Converts the message to a dictionary suitable for LLM APIs."""
        msg_dict = {"role": self.role.value, "content": self.content}
        if self.name:
            msg_dict["name"] = self.name
        return msg_dict
