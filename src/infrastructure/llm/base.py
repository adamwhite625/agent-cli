"""
Base interface for LLM providers.
"""

from abc import ABC, abstractmethod
from typing import AsyncGenerator


class BaseLLMProvider(ABC):
    """
    Abstract base class defining the contract for all LLM providers.
    """

    @abstractmethod
    async def chat_stream(self, messages: list[dict]) -> AsyncGenerator[str, None]:
        """
        Sends messages to the LLM and streams the response back chunk by chunk.

        Args:
            messages (list[dict]): A list of message dictionaries (e.g., {"role": "user", "content": "hello"}).

        Yields:
            str: The generated text chunk.
        """
        pass

    @abstractmethod
    async def chat_with_tools(self, messages: list[dict], tools: list[dict]):
        """
        Sends conversation context alongside tool definitions to the LLM.

        Args:
            messages (list[dict]): Conversation message history.
            tools (list[dict]): Tool schema specifications.

        Returns:
            The raw response message object from the LLM client.
        """
        pass
