from abc import ABC, abstractmethod
from typing import Optional

from pydantic import BaseModel, Field


class ToolResult(BaseModel):
    """Encapsulates the output and status of a tool execution."""

    success: bool = Field(..., description="Indicates if the tool execution succeeded.")
    output: str = Field(default="", description="The output produced by the tool.")
    error: Optional[str] = Field(None, description="Error message if execution failed.")


class BaseTool(ABC):
    """Abstract base class defining the interface for executable tools."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Returns the unique tool identifier."""
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        """Returns a concise description of tool capabilities."""
        pass

    @abstractmethod
    def get_schema(self) -> dict:
        """Returns the JSON Schema format expected by the LLM function calling API."""
        pass

    @abstractmethod
    async def execute(self, **kwargs) -> ToolResult:
        """Executes tool logic with supplied arguments."""
        pass
