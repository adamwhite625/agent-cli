import pytest
from unittest.mock import AsyncMock, MagicMock
from mcp.types import Tool as McpTool
from mcp.types import CallToolResult, TextContent

from src.infrastructure.mcp.bridge import McpToolWrapper


@pytest.fixture
def mock_session():
    session = AsyncMock()
    return session


@pytest.fixture
def sample_mcp_tool():
    return McpTool(
        name="test_tool",
        description="A test tool",
        inputSchema={
            "type": "object",
            "properties": {
                "arg1": {"type": "string"}
            },
            "required": ["arg1"]
        }
    )


class TestMcpToolWrapper:

    def test_initialization_and_properties(self, mock_session, sample_mcp_tool):
        wrapper = McpToolWrapper(mock_session, sample_mcp_tool, "github")
        
        # Name should be prefixed
        assert wrapper.name == "github_test_tool"
        assert wrapper.description == "A test tool"
        
    def test_get_schema(self, mock_session, sample_mcp_tool):
        wrapper = McpToolWrapper(mock_session, sample_mcp_tool, "github")
        schema = wrapper.get_schema()
        
        assert schema["type"] == "function"
        assert schema["function"]["name"] == "github_test_tool"
        assert schema["function"]["description"] == "A test tool"
        assert schema["function"]["parameters"]["properties"]["arg1"]["type"] == "string"

    @pytest.mark.asyncio
    async def test_execute_success(self, mock_session, sample_mcp_tool):
        wrapper = McpToolWrapper(mock_session, sample_mcp_tool, "github")
        
        # Mock successful response
        mock_result = CallToolResult(
            content=[TextContent(type="text", text="Tool execution successful")]
        )
        mock_session.call_tool.return_value = mock_result
        
        result = await wrapper.execute(arg1="value1")
        
        assert result.success is True
        assert result.output == "Tool execution successful"
        mock_session.call_tool.assert_called_once_with("test_tool", arguments={"arg1": "value1"})

    @pytest.mark.asyncio
    async def test_execute_error_response(self, mock_session, sample_mcp_tool):
        wrapper = McpToolWrapper(mock_session, sample_mcp_tool, "github")
        
        # Mock error response from MCP server
        mock_result = CallToolResult(
            is_error=True,
            content=[TextContent(type="text", text="Permission denied")]
        )
        mock_session.call_tool.return_value = mock_result
        
        result = await wrapper.execute(arg1="value1")
        
        assert result.success is False
        assert result.error == "Permission denied"

    @pytest.mark.asyncio
    async def test_execute_exception(self, mock_session, sample_mcp_tool):
        wrapper = McpToolWrapper(mock_session, sample_mcp_tool, "github")
        
        # Mock exception during call
        mock_session.call_tool.side_effect = Exception("Connection lost")
        
        result = await wrapper.execute(arg1="value1")
        
        assert result.success is False
        assert "Connection lost" in result.error
