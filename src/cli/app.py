"""
The main CLI application loop handling user input and interactions.
"""

import asyncio

from prompt_toolkit import PromptSession
from prompt_toolkit.patch_stdout import patch_stdout

from src.agent.orchestrator import AgentOrchestrator
from src.cli.commands import handle_slash_command
from src.cli.renderer import print_assistant_message, print_error, print_welcome
from src.conversation.manager import ConversationManager
from src.domain.message import Role
from src.infrastructure.llm.factory import get_llm_provider
from src.shared.exceptions import VoiceCLIError
from src.tools.registry import create_default_registry


async def chat_loop():
    """Runs the interactive chat loop with agentic capabilities."""
    print_welcome()

    conv_manager = ConversationManager()
    llm_provider = get_llm_provider()
    tool_registry = create_default_registry()
    agent = AgentOrchestrator(llm_provider, tool_registry)
    session = PromptSession()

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

            response = await agent.run(context)

            if response:
                print_assistant_message(response)
                conv_manager.add_message(Role.ASSISTANT, response)

        except (KeyboardInterrupt, EOFError):
            handle_slash_command("/exit", conv_manager)
        except VoiceCLIError as e:
            print_error(str(e))
        except Exception as e:
            print_error(f"An unexpected error occurred: {str(e)}")


def start_app():
    """Entrypoint to run the async chat loop."""
    try:
        asyncio.run(chat_loop())
    except KeyboardInterrupt:
        pass
