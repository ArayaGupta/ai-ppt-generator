from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import AnyHttpUrl, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Validated application configuration sourced exclusively from the environment."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "AI Presentation Studio"
    app_env: str = "development"
    debug: bool = False
    api_v1_prefix: str = "/api/v1"
    database_url: str
    database_url_sync: str
    jwt_secret_key: str = Field(min_length=32)
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = Field(default=60, gt=0)
    refresh_token_expire_days: int = Field(default=14, gt=0)
    frontend_url: AnyHttpUrl = "http://localhost:3000"
    backend_url: AnyHttpUrl = "http://localhost:8000"
    log_level: str = "INFO"
    llm_provider: str = "gemini"
    gemini_api_key: str | None = None
    gemini_model: str = "gemini-2.5-flash"
    redis_url: str | None = None
    openai_api_key: str | None = None
    ollama_base_url: str | None = None
    pexels_api_key: str | None = None
    pixabay_api_key: str | None = None
    unsplash_access_key: str | None = None
    upload_directory: Path = Path("uploads")
    generated_presentation_directory: Path = Path("generated")


@lru_cache
def get_settings() -> Settings:
    return Settings()

