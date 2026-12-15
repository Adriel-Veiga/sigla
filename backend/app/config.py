from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="SIGLA_", extra="ignore")

    database_url: str = "sqlite:///./sigla.db"
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]
    session_cookie_secure: bool = False


@lru_cache
def get_settings() -> Settings:
    return Settings()
