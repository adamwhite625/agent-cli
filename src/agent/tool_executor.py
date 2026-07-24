from src.infrastructure.logger import app_logger
from src.tools.base import ToolResult
from src.tools.registry import ToolRegistry


class ToolExecutor:
    """Dispatches and manages the execution of requested tool calls."""

    def __init__(self, registry: ToolRegistry):
        """Initializes executor with a ToolRegistry instance."""
        self.registry = registry

    async def execute_tool_call(self, tool_name: str, arguments: dict) -> ToolResult:
        """Looks up target tool in registry and runs it with provided arguments."""
        tool = self.registry.get_tool(tool_name)

        if tool is None:
            available = self.registry.list_tools()
            app_logger.warning(f"Tool '{tool_name}' not found in registry.")
            return ToolResult(
                success=False,
                error=f"Tool '{tool_name}' is unavailable. Registered tools: {available}",
            )

        app_logger.info(f"Executing tool '{tool_name}' with arguments: {arguments}")

        try:
            result = await tool.execute(**arguments)
            app_logger.info(f"Tool '{tool_name}' completed. Success: {result.success}")
            return result
        except Exception as e:
            app_logger.error(f"Execution error in tool '{tool_name}': {str(e)}")
            return ToolResult(
                success=False, error=f"Tool execution exception: {str(e)}"
            )
