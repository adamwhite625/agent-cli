"""
Handles built-in slash commands for the CLI.
"""

import sys

from src.cli.renderer import print_info, print_welcome
from src.conversation.manager import ConversationManager
from src.infrastructure.config import config


def handle_slash_command(command: str, conv_manager: ConversationManager) -> bool:
    """
    Processes a slash command and executes the corresponding action.

    Args:
        command: The user input string starting with '/'.
        conv_manager: The active conversation manager.

    Returns:
        True if it was a valid command and handled, False otherwise.
    """
    cmd = command.strip().lower()

    if cmd == "/help":
        print_welcome()
        return True

    if cmd == "/clear":
        conv_manager.clear_history()
        print_info("Conversation history cleared.")
        return True

    if cmd == "/model":
        print_info(f"Current LLM Provider: {config.LLM_PROVIDER}")
        print_info(f"Current LLM Model: {config.LLM_MODEL}")
        return True

    if cmd == "/history":
        history = conv_manager.get_history()
        if not history:
            print_info("No conversation history.")
        else:
            for msg in history:
                role_label = msg.role.value.upper()
                print_info(f"[{role_label}]: {msg.content[:120]}")
        return True

    if cmd == "/sessions":
        sessions = conv_manager.get_recent_sessions(limit=10)
        if not sessions:
            print_info("No previous sessions found.")
        else:
            print_info("Recent sessions:")
            for s in sessions:
                status = "ended" if s.get("ended_at") else "active"
                summary = s.get("summary") or "No summary"
                print_info(
                    f"  [{status}] {s['session_id'][:8]}... "
                    f"({s['created_at']}) - {summary[:60]}"
                )
        return True

    if cmd == "/index":
        _handle_index_command()
        return True

    if cmd in ("/exit", "/quit"):
        conv_manager.end_session()
        conv_manager.close()
        print_info("Goodbye! Shutting down gracefully...")
        sys.exit(0)

    print_info(f"Unknown command: {command}. Type /help for available commands.")
    return True


def _handle_index_command():
    """Triggers codebase indexing via the RAG pipeline."""
    try:
        from src.rag.indexer import CodebaseIndexer
        from src.rag.vector_store import VectorStore

        print_info("Indexing codebase... This may take a moment.")
        indexer = CodebaseIndexer()
        store = VectorStore()

        chunks = list(indexer.scan())
        store.add_chunks(chunks)
        print_info(f"Indexed {len(chunks)} chunks from the workspace.")
    except ImportError:
        print_info(
            "RAG dependencies not installed. "
            "Run: pip install chromadb sentence-transformers"
        )
    except Exception as e:
        print_info(f"Indexing failed: {str(e)}")

