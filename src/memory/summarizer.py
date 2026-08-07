"""
Automatically compresses long conversation histories to fit within the LLM context window.
"""

from src.infrastructure.llm.base import BaseLLMProvider
from src.infrastructure.logger import app_logger

SUMMARIZE_PROMPT = (
    "Summarize the following conversation into a concise paragraph (under 200 words). "
    "Preserve key facts: user's name, decisions made, files edited, commands run, "
    "and any unresolved issues. Do not include greetings or filler."
)

# Number of recent messages to keep verbatim after summarization
KEEP_RECENT_COUNT = 10

# Trigger summarization when message count exceeds this threshold
SUMMARIZE_THRESHOLD = 50


class ContextSummarizer:
    """
    Detects when conversation history is too long, sends older messages
    to the LLM for compression, and replaces them with a summary paragraph.
    """

    def __init__(self, llm_provider: BaseLLMProvider):
        """Initializes with an LLM provider for generating summaries."""
        self.llm = llm_provider

    async def should_summarize(self, messages: list[dict]) -> bool:
        """Checks if the conversation is long enough to trigger summarization."""
        return len(messages) > SUMMARIZE_THRESHOLD

    async def summarize(self, messages: list[dict]) -> list[dict]:
        """
        Compresses the message history by summarizing older messages.
        Returns a shorter list: [summary_message] + [recent messages].
        """
        if len(messages) <= SUMMARIZE_THRESHOLD:
            return messages

        # Split into old (to summarize) and recent (to keep)
        old_messages = messages[:-KEEP_RECENT_COUNT]
        recent_messages = messages[-KEEP_RECENT_COUNT:]

        # Build the text to summarize
        conversation_text = "\n".join(
            f"{msg['role'].upper()}: {msg['content']}" for msg in old_messages
        )

        # Ask LLM to summarize
        summary_request = [
            {"role": "system", "content": SUMMARIZE_PROMPT},
            {"role": "user", "content": conversation_text},
        ]

        summary_text = ""
        async for chunk in self.llm.chat_stream(summary_request):
            summary_text += chunk

        app_logger.info(
            f"Summarized {len(old_messages)} messages into "
            f"{len(summary_text)} characters"
        )

        # Return: summary as a system message + recent messages
        summary_message = {
            "role": "system",
            "content": f"[Previous conversation summary]: {summary_text}",
        }

        return [summary_message] + recent_messages
