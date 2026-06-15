from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    DATABASE_URL: str = "postgresql+asyncpg://papertrail:papertrail@localhost:5432/papertrail"
    REDIS_URL: str = "redis://localhost:6379/0"
    CROSSREF_MAILTO: str = "admin@example.com"
    SEMANTIC_SCHOLAR_API_KEY: str = ""
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    MAX_UPLOAD_MB: int = 50
    UPLOAD_DIR: str = "/tmp/papertrail_uploads"
    CORS_ORIGINS: list[str] = ["http://localhost:8080", "http://localhost:3000"]


@lru_cache
def get_settings() -> Settings:
    return Settings()
