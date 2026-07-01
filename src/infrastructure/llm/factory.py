"""
Factory for instantiating the appropriate LLM provider.
"""
from src.infrastructure.llm.base import BaseLLMProvider
from src.infrastructure.llm.openai_provider import OpenAIProvider
from src.infrastructure.config import config
from src.shared.exceptions import ConfigurationError

def get_llm_provider() -> BaseLLMProvider:
    """
    Creates and returns an instance of the configured LLM provider.
    
    Returns:
        BaseLLMProvider: The initialized LLM provider.
        
    Raises:
        ConfigurationError: If the configured provider is not supported.
    """
    provider_name = config.LLM_PROVIDER.lower()
    
    if provider_name == "openai":
        return OpenAIProvider()
    else:
        raise ConfigurationError(f"Unsupported LLM provider: {provider_name}")
