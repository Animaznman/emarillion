"""
Emarillion - Configuration
"""

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # App
    app_name: str = "Emarillion"
    app_version: str = "0.1.0"
    debug: bool = False

    # Backend
    backend_host: str = "127.0.0.1"
    backend_port: int = 8000

    # LLM
    llm_model: str = "default"
    llm_base_url: str = "http://127.0.0.1:8080/v1"
    llm_timeout: int = 60
    llm_max_retries: int = 3

    # Storage
    storage_dir: str = "data"

    # Logging
    log_level: str = "INFO"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    """Return cached settings instance."""
    return Settings()
