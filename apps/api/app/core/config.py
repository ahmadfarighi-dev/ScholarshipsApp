from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_ignore_empty=True, extra="ignore")

    database_url: str = Field(default="sqlite+pysqlite:///./dev.db", validation_alias="API_DATABASE_URL")
    jwt_secret: str = Field(default="change-me", validation_alias="API_JWT_SECRET")
    jwt_expire_minutes: int = Field(default=60 * 24 * 7, validation_alias="API_JWT_EXPIRE_MINUTES")


@lru_cache
def get_settings() -> Settings:
    return Settings()
