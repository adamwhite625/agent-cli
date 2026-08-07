import json
from typing import AsyncGenerator

from src.agent.tool_executor import ToolExecutor
from src.domain.message import Role
from src.infrastructure.llm.base import BaseLLMProvider
from src.infrastructure.logger import app_logger
from src.tools.registry import ToolRegistry

MAX_AGENT_ITERATIONS = 10


class AgentOrchestrator:
    """Coordinates the ReAct (Reasoning and Acting) agent loop."""

    def __init__(self, llm_provider: BaseLLMProvider, tool_registry: ToolRegistry):
        """Initializes orchestrator with LLM provider and tool registry."""
        self.llm = llm_provider
        self.tool_executor = ToolExecutor(tool_registry)
        self.tool_schemas = tool_registry.get_all_schemas()

    async def run(self, messages: list[dict]) -> str:
        """Runs iterative reasoning and tool execution until a final text response is produced."""
        working_messages = list(messages)

        for iteration in range(MAX_AGENT_ITERATIONS):
            app_logger.debug(
                f"Agent reasoning iteration {iteration + 1}/{MAX_AGENT_ITERATIONS}"
            )

            response = await self.llm.chat_with_tools(
                messages=working_messages, tools=self.tool_schemas
            )

            # If LLM produces direct text without requesting tool execution
            if response.content and not getattr(response, "tool_calls", None):
                return response.content

            # Process tool calls and loop back
            should_continue = await self._handle_tool_calls(
                response, working_messages
            )
            if not should_continue:
                break

        app_logger.warning("Reached maximum agent reasoning iterations.")
        return "Task could not be completed within iteration limit."

    async def run_stream(
        self, messages: list[dict]
    ) -> AsyncGenerator[str, None]:
        """
        Hybrid streaming: runs the ReAct loop non-streaming for tool calls,
        then streams the final text response chunk by chunk via chat_stream.
        """
        working_messages = list(messages)

        for iteration in range(MAX_AGENT_ITERATIONS):
            app_logger.debug(
                f"Agent streaming iteration {iteration + 1}/{MAX_AGENT_ITERATIONS}"
            )

            response = await self.llm.chat_with_tools(
                messages=working_messages, tools=self.tool_schemas
            )

            # If LLM produces a final text response, re-stream it
            if response.content and not getattr(response, "tool_calls", None):
                # Stream the final response using chat_stream for real-time output
                async for chunk in self.llm.chat_stream(working_messages):
                    yield chunk
                return

            # Process tool calls and loop back
            should_continue = await self._handle_tool_calls(
                response, working_messages
            )
            if not should_continue:
                break

        app_logger.warning("Reached maximum agent reasoning iterations.")
        yield "Task could not be completed within iteration limit."

    async def _handle_tool_calls(
        self, response, working_messages: list[dict]
    ) -> bool:
        """Executes tool calls from the LLM response and appends results to messages."""
        tool_calls = getattr(response, "tool_calls", None)
        if not tool_calls:
            return False

        assistant_msg = {
            "role": Role.ASSISTANT.value,
            "content": response.content or "",
            "tool_calls": [
                {
                    "id": tc.id,
                    "type": "function",
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments,
                    },
                }
                for tc in tool_calls
            ],
        }
        working_messages.append(assistant_msg)

        for tc in tool_calls:
            tool_name = tc.function.name
            try:
                args = (
                    json.loads(tc.function.arguments)
                    if isinstance(tc.function.arguments, str)
                    else tc.function.arguments
                )
            except Exception:
                args = {}

            result = await self.tool_executor.execute_tool_call(tool_name, args)
            tool_output = (
                result.output if result.success else f"ERROR: {result.error}"
            )

            working_messages.append(
                {
                    "role": Role.TOOL.value,
                    "tool_call_id": tc.id,
                    "name": tool_name,
                    "content": tool_output,
                }
            )

        return True
