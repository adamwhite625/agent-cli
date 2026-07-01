import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from src.shared.exceptions import ConfigurationError

class AppSettings(BaseSettings):
    """
    Class quản lý cấu hình tập trung cho toàn bộ ứng dụng.
    Tự động đọc các biến từ môi trường (Environment Variables) hoặc từ file .env.
    """
    
    # LLM Configuration
    OPENAI_API_KEY: str = ""
    LLM_PROVIDER: str = "openai"
    LLM_MODEL: str = "gpt-4o-mini"
    
    # App Settings
    LOG_LEVEL: str = "INFO"
    MAX_HISTORY_LENGTH: int = 20

    # Pydantic Settings Config
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore" # Bỏ qua các biến thừa trong .env không được định nghĩa ở đây
    )

def load_config() -> AppSettings:
    """
    Hàm khởi tạo và tải cấu hình.
    Raises:
        ConfigurationError: Nếu API Key bị thiếu hoặc cấu hình không hợp lệ.
    """
    try:
        settings = AppSettings()
        # Xác thực logic phụ thêm (nếu cần)
        if not settings.OPENAI_API_KEY and settings.LLM_PROVIDER == "openai":
            # Trong thực tế có thể log warning thay vì raise luôn tuỳ mục đích,
            # nhưng đây là ví dụ bắt buộc phải có key nếu dùng openai.
            raise ValueError("OPENAI_API_KEY is required when LLM_PROVIDER is openai")
            
        return settings
    except Exception as e:
        raise ConfigurationError(f"Failed to load configuration: {str(e)}") from e

# Khởi tạo một instance duy nhất (Singleton) để dùng chung
config = load_config()
