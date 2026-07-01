import pytest
import os
from src.infrastructure.config import AppSettings, load_config
from src.shared.exceptions import ConfigurationError

def test_app_settings_default():
    """Verifies AppSettings initializes correctly with default values."""
    if "OPENAI_API_KEY" in os.environ:
        del os.environ["OPENAI_API_KEY"]
    
    settings = AppSettings(OPENAI_API_KEY="test_key", LLM_PROVIDER="test_provider")
    
    assert settings.OPENAI_API_KEY == "test_key"
    assert settings.LLM_PROVIDER == "test_provider"
    assert settings.LOG_LEVEL == "INFO"
    assert settings.MAX_HISTORY_LENGTH == 20

def test_load_config_missing_openai_key():
    """Verifies load_config raises ConfigurationError if OPENAI_API_KEY is missing."""
    os.environ["LLM_PROVIDER"] = "openai"
    os.environ["OPENAI_API_KEY"] = "" 
    
    with pytest.raises(ConfigurationError) as excinfo:
        load_config()
        
    assert "OPENAI_API_KEY is required" in str(excinfo.value)
    
    del os.environ["LLM_PROVIDER"]
    del os.environ["OPENAI_API_KEY"]
