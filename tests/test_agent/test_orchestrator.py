from typing import AsyncGenerator

import pytest

from src.agent.orchestrator import AgentOrchestrator
from src.infrastructure.llm.base import BaseLLMProvider
from src.tools.base import BaseTool, ToolResult
from src.tools.registry import ToolRegistry


class DummyMessage:
    """Mock message response object from LLM."""

    def __init__(self, content=None, tool_calls=None):
        self.content = content
        self.tool_calls = tool_calls


class DummyLLM(BaseLLMProvider):
    """Mock LLM provider for testing agent orchestrator loop."""

    def __init__(self, responses):
        self.responses = list(responses)

    async def chat_stream(self, messages: list[dict]) -> AsyncGenerator[str, None]:
        yield "stub"

    async def chat_with_tools(self, messages: list[dict], tools: list[dict]):
        return self.responses.pop(0)


class SimpleTool(BaseTool):
    """Dummy tool for testing execution."""

    @property
    def name(self) -> str:
        return "simple_tool"

    @property
    def description(self) -> str:
        return "Simple test tool."

    def get_schema(self) -> dict:
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": {"type": "object", "properties": {}},
            },
        }

    async def execute(self, **kwargs) -> ToolResult:
        return ToolResult(success=True, output="tool executed successfully")


@pytest.mark.asyncio
async def test_orchestrator_direct_text_response():
    """Verifies that orchestrator returns content directly when no tool call is requested."""
    mock_llm = DummyLLM([DummyMessage(content="Hello user")])
    registry = ToolRegistry()
    orchestrator = AgentOrchestrator(mock_llm, registry)

    response = await orchestrator.run([{"role": "user", "content": "Hi"}])
    assert response == "Hello user"


@pytest.mark.asyncio
async def test_orchestrator_tool_call_loop():
    """Verifies that orchestrator executes requested tool calls and processes final response."""

    class MockToolCallFunction:
        def __init__(self, name, arguments):
            self.name = name
            self.arguments = arguments

    class MockToolCall:
        def __init__(self, id_val, name, arguments):
            self.id = id_val
            self.function = MockToolCallFunction(name, arguments)

    tool_call = MockToolCall("call_1", "simple_tool", "{}")
    responses = [
        DummyMessage(content="", tool_calls=[tool_call]),
        DummyMessage(content="Final answer after tool execution"),
    ]

    mock_llm = DummyLLM(responses)
    registry = ToolRegistry()
    registry.register(SimpleTool())
    orchestrator = AgentOrchestrator(mock_llm, registry)

    response = await orchestrator.run([{"role": "user", "content": "Run tool"}])
    assert response == "Final answer after tool execution"
