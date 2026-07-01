"""
Defines the Session entity representing a conversation thread.
"""
import uuid
from datetime import datetime
from pydantic import BaseModel, Field
from typing import List
from src.domain.message import Message

class Session(BaseModel):
    """
    Represents a single conversation session.
    """
    session_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = Field(default_factory=datetime.utcnow)
    messages: List[Message] = Field(default_factory=list)
