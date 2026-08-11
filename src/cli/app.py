"""
The main CLI application loop handling user input and interactions.
"""

import asyncio

from prompt_toolkit import PromptSession
from prompt_toolkit.patch_stdout import patch_stdout
from rich.live import Live
from rich.markdown import Markdown

from src.agent.orchestrator import AgentOrchestrator
from src.cli.commands import handle_slash_command
from src.cli.renderer import get_console, print_error, print_welcome
from src.conversation.manager import ConversationManager
from src.domain.message import Role
from src.infrastructure.llm.factory import get_llm_provider
from src.shared.exceptions import VoiceCLIError
from src.tools.registry import create_default_registry, load_mcp_tools
from src.infrastructure.mcp.client_manager import McpClientManager


async def chat_loop():
    """Runs the interactive chat loop with agentic capabilities and streaming output."""
    print_welcome()

    conv_manager = ConversationManager()
    llm_provider = get_llm_provider()
    tool_registry = create_default_registry()
    
    # Initialize MCP Clients
    mcp_manager = McpClientManager()
    try:
        await load_mcp_tools(tool_registry, mcp_manager)
    except Exception as e:
        print_error(f"Failed to load MCP tools: {e}")

    agent = AgentOrchestrator(llm_provider, tool_registry)
    console = get_console()
    session = PromptSession()

    try:
        while True:
            try:
                with patch_stdout():
                    user_input = await session.prompt_async("You: ")

                if not user_input.strip():
                    continue

                if user_input.startswith("/"):
                    handle_slash_command(user_input, conv_manager)
                    continue

                conv_manager.add_message(Role.USER, user_input)
                context = conv_manager.get_context_for_llm()

                # Stream the final response with live Markdown rendering
                current_response = ""
                with Live(
                    Markdown("..."), console=console, refresh_per_second=15
                ) as live:
                    try:
                        async for chunk in agent.run_stream(context):
                            current_response += chunk
                            live.update(Markdown(current_response))
                    except Exception as e:
                        live.update(Markdown(f"**Error during generation:** {str(e)}"))
                        raise e

                # Save assistant response to history
                if current_response:
                    conv_manager.add_message(Role.ASSISTANT, current_response)

            except (KeyboardInterrupt, EOFError):
                handle_slash_command("/exit", conv_manager)
            except VoiceCLIError as e:
                print_error(str(e))
            except Exception as e:
                print_error(f"An unexpected error occurred: {str(e)}")
    finally:
        await mcp_manager.cleanup()


def start_app():
    """Entrypoint to run the async chat loop."""
    try:
        asyncio.run(chat_loop())
    except KeyboardInterrupt:
        pass

