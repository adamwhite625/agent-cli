"""
OpenAI API integration for the AI Agent.
"""
from typing import AsyncGenerator
from openai import AsyncOpenAI
from openai import OpenAIError
from src.infrastructure.llm.base import BaseLLMProvider
from src.infrastructure.config import config
from src.shared.exceptions import LLMConnectionError
from src.infrastructure.logger import app_logger

class OpenAIProvider(BaseLLMProvider):
    """
    Implementation of the LLM provider using OpenAI's API.
    """
    
    def __init__(self):
        """Initializes the AsyncOpenAI client using the configured API key."""
        try:
            self.client = AsyncOpenAI(api_key=config.OPENAI_API_KEY)
            self.model = config.LLM_MODEL
            app_logger.debug(f"OpenAIProvider initialized with model: {self.model}")
        except Exception as e:
            app_logger.error(f"Failed to initialize OpenAI client: {str(e)}")
            raise LLMConnectionError(f"OpenAI initialization failed: {str(e)}") from e

    async def chat_stream(self, messages: list[dict]) -> AsyncGenerator[str, None]:
        """
        Streams responses from the OpenAI API.
        
        Args:
            messages (list[dict]): A list of conversation messages.
            
        Yields:
            str: Each chunk of the generated response.
            
        Raises:
            LLMConnectionError: If the API request fails.
        """
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                stream=True
            )
            
            async for chunk in response:
                if chunk.choices[0].delta.content is not None:
                    yield chunk.choices[0].delta.content
                    
        except OpenAIError as e:
            app_logger.error(f"OpenAI API Error: {str(e)}")
            raise LLMConnectionError(f"OpenAI API request failed: {str(e)}") from e
        except Exception as e:
            app_logger.error(f"Unexpected error during LLM streaming: {str(e)}")
            raise LLMConnectionError(f"Unexpected error: {str(e)}") from e
