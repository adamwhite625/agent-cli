"""
Domain entities for the memory subsystem.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class Preference(BaseModel):
    """Represents a stored user preference as a key-value pair."""

    key: str = Field(..., description="The preference identifier.")
    value: str = Field(..., description="The preference value.")
    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="Timestamp of last update.",
    )


class TaskHistory(BaseModel):
    """Represents a past task or action performed by the agent."""

    session_id: str = Field(..., description="The session this task belongs to.")
    description: str = Field(..., description="Brief description of the task.")
    status: str = Field(
        default="completed", description="Task status: completed, failed, cancelled."
    )
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="When the task was executed.",
    )
    result_summary: Optional[str] = Field(
        None, description="Short summary of the task outcome."
    )
