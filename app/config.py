from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "ShareBox"
    secret_key: str = "sharebox-dev-secret-change-me"
    database_url: str = "sqlite:///./data/sharebox.db"
    storage_dir: Path = Path("./storage")
    max_upload_bytes: int = 10 * 1024 * 1024
    session_cookie: str = "sharebox_session"
    session_max_age: int = 60 * 60 * 24 * 7


@lru_cache
def get_settings() -> Settings:
    return Settings()
