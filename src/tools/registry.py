from typing import Dict, List, Optional

from src.infrastructure.logger import app_logger
from src.tools.base import BaseTool


class ToolRegistry:
    """Registry managing available tool instances and exposing schema declarations."""

    def __init__(self):
        """Initializes empty tool storage."""
        self._tools: Dict[str, BaseTool] = {}

    def register(self, tool: BaseTool) -> None:
        """Registers a tool instance."""
        self._tools[tool.name] = tool
        app_logger.debug(f"Registered tool: {tool.name}")

    def get_tool(self, name: str) -> Optional[BaseTool]:
        """Retrieves a registered tool by name."""
        return self._tools.get(name)

    def get_all_schemas(self) -> List[dict]:
        """Exports JSON Schema definitions for all registered tools."""
        return [tool.get_schema() for tool in self._tools.values()]

    def list_tools(self) -> List[str]:
        """Returns list of registered tool names."""
        return list(self._tools.keys())


def create_default_registry() -> ToolRegistry:
    """Instantiates a ToolRegistry populated with core default tools."""
    from src.tools.file_system import FileSystemTool
    from src.tools.terminal import TerminalTool

    registry = ToolRegistry()
    registry.register(TerminalTool())
    registry.register(FileSystemTool())
    return registry
