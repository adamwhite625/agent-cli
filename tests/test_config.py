import pytest
import os
from src.infrastructure.config import AppSettings, load_config
from src.shared.exceptions import ConfigurationError

def test_app_settings_default():
    """Kiểm tra khởi tạo AppSettings với các giá trị mặc định khi không có .env."""
    # Xoá biến môi trường (nếu có) để test giá trị mặc định
    if "OPENAI_API_KEY" in os.environ:
        del os.environ["OPENAI_API_KEY"]
    
    # Tạo settings truyền trực tiếp các giá trị bắt buộc
    settings = AppSettings(OPENAI_API_KEY="test_key", LLM_PROVIDER="test_provider")
    
    assert settings.OPENAI_API_KEY == "test_key"
    assert settings.LLM_PROVIDER == "test_provider"
    assert settings.LOG_LEVEL == "INFO" # Test default value
    assert settings.MAX_HISTORY_LENGTH == 20 # Test default value

def test_load_config_missing_openai_key():
    """Kiểm tra load_config sẽ raise lỗi nếu thiếu OPENAI_API_KEY khi provider là openai."""
    # Bắt buộc đặt qua env hoặc tham số vì pydantic_settings đọc từ nhiều nguồn
    os.environ["LLM_PROVIDER"] = "openai"
    os.environ["OPENAI_API_KEY"] = "" 
    
    with pytest.raises(ConfigurationError) as excinfo:
        load_config()
        
    assert "OPENAI_API_KEY is required" in str(excinfo.value)
    
    # Cleanup môi trường sau test
    del os.environ["LLM_PROVIDER"]
    del os.environ["OPENAI_API_KEY"]
