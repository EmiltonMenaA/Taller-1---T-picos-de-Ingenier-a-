from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuración global cargada desde variables de entorno."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "E-commerce Chat AI"
    database_url: str = "sqlite:///./data/ecommerce_chat.db"
    gemini_api_key: str | None = None
    gemini_model: str = "gemini-2.5-flash"
    chat_history_limit: int = 6
    jwt_secret_key: str = "change-me-in-production"
    redis_url: str | None = None
    environment: str = "development"


@lru_cache

def get_settings() -> Settings:
    """Retorna la configuración cacheada de la aplicación."""
    return Settings()
