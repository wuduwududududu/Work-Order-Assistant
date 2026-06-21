from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    APP_NAME: str = "AI 工单运营助手"
    DEBUG: bool = True
    DATABASE_URL: str = "sqlite:///./tickets.db"
    DEEPSEEK_API_KEY: str = ""
    DEEPSEEK_BASE_URL: str = "https://api.deepseek.com"
    DEEPSEEK_MODEL: str = "deepseek-chat"
    REQUEST_TIMEOUT_SECONDS: int = Field(default=30, ge=1, le=120)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
