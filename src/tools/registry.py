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
    """Instantiates a ToolRegistry populated with all built-in tools."""
    from src.infrastructure.config import config
    from src.tools.docker import DockerTool
    from src.tools.file_system import FileSystemTool
    from src.tools.git import GitTool
    from src.tools.terminal import TerminalTool

    registry = ToolRegistry()
    registry.register(TerminalTool())
    registry.register(FileSystemTool())
    registry.register(GitTool())
    registry.register(DockerTool())

    # Register web search only when API key is available
    if config.TINYFISH_API_KEY:
        from src.tools.web_search import WebSearchTool

        registry.register(WebSearchTool())
        app_logger.info("WebSearchTool enabled (TinyFish API key found).")

    app_logger.info(
        f"Tool registry initialized with {len(registry.list_tools())} tools: "
        f"{registry.list_tools()}"
    )
    return registry


def create_registry_with_rag(vector_store) -> ToolRegistry:
    """Creates a registry with all default tools plus the CodeSearchTool."""
    from src.tools.code_search import CodeSearchTool

    registry = create_default_registry()
    registry.register(CodeSearchTool(vector_store))

    app_logger.info("CodeSearchTool added to registry.")
    return registry


async def load_mcp_tools(registry: ToolRegistry, client_manager) -> None:
    """Fetches tools from the initialized MCP client manager and registers them."""
    await client_manager.initialize_all()
    mcp_tools = client_manager.get_all_tools()
    
    for tool in mcp_tools:
        registry.register(tool)
        
    if mcp_tools:
        app_logger.info(f"Registered {len(mcp_tools)} MCP tools into the registry.")


