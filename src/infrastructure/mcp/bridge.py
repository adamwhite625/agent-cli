"""
Provides the bridge between the internal ToolRegistry (BaseTool) and MCP tools.
"""

from typing import Any, Dict

from mcp.client.session import ClientSession
from mcp.types import Tool as McpTool

from src.tools.base import BaseTool, ToolResult


class McpToolWrapper(BaseTool):
    """
    Wraps an MCP tool (from an external MCP server) as a local BaseTool.
    """

    def __init__(self, session: ClientSession, mcp_tool: McpTool, server_name: str):
        """
        Args:
            session: The active ClientSession to the MCP server.
            mcp_tool: The tool definition returned by the MCP server.
            server_name: The name of the server (for prefixing or logging).
        """
        self._session = session
        self._mcp_tool = mcp_tool
        self._server_name = server_name
        # To avoid naming collisions between servers (e.g. github_search vs local_search)
        self._name = f"{server_name}_{mcp_tool.name}"

    @property
    def name(self) -> str:
        """Returns the unique tool identifier."""
        return self._name

    @property
    def description(self) -> str:
        """Returns a concise description of tool capabilities."""
        return self._mcp_tool.description or f"MCP tool {self._mcp_tool.name}"

    def get_schema(self) -> dict:
        """Returns the JSON Schema format expected by the LLM function calling API."""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self._mcp_tool.input_schema,
            },
        }

    async def execute(self, **kwargs) -> ToolResult:
        """Executes tool logic via the MCP ClientSession."""
        try:
            # We call the tool on the MCP server with its original name
            result = await self._session.call_tool(self._mcp_tool.name, arguments=kwargs)

            if getattr(result, "is_error", False) or getattr(result, "isError", False):
                error_msg = "\n".join([c.text for c in result.content if c.type == "text"])
                return ToolResult(success=False, error=error_msg)

            output_text = "\n".join(
                [c.text for c in result.content if c.type == "text" and hasattr(c, "text")]
            )
            return ToolResult(success=True, output=output_text)

        except Exception as e:
            return ToolResult(success=False, error=f"MCP Error: {str(e)}")
