from pydantic_settings import BaseSettings, SettingsConfigDict

from src.shared.exceptions import ConfigurationError


class AppSettings(BaseSettings):
    """
    Centralized configuration manager reading from environment variables or .env file.
    """

    OPENAI_API_KEY: str = ""
    TINYFISH_API_KEY: str = ""
    GITHUB_PERSONAL_ACCESS_TOKEN: str = ""
    POSTGRES_DATABASE_URL: str = ""
    LLM_PROVIDER: str = "openai"
    LLM_MODEL: str = "gpt-4o-mini"

    LOG_LEVEL: str = "INFO"
    MAX_HISTORY_LENGTH: int = 20

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )


def load_config() -> AppSettings:
    """
    Loads and validates the application configuration.
    """
    try:
        settings = AppSettings()

        if not settings.OPENAI_API_KEY and settings.LLM_PROVIDER == "openai":
            raise ValueError("OPENAI_API_KEY is required when LLM_PROVIDER is openai")

        return settings
    except Exception as e:
        raise ConfigurationError(f"Failed to load configuration: {str(e)}") from e


config = load_config()
