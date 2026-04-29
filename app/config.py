from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "telegram-qr-attendance"
    app_env: str = Field(default="development")

    database_url: str = Field(default="postgresql+asyncpg://postgres:postgres@localhost:5432/attendance")

    bot_token: str = Field(default="")
    bot_username: str = Field(default="")
    jwt_secret: str = Field(default="change-me")
    jwt_algorithm: str = Field(default="HS256")

    default_session_seconds: int = Field(default=300)
    optional_session_seconds: int = Field(default=300)
    default_late_window_minutes: int = Field(default=15)
    default_geofence_radius_m: int = Field(default=100)
    auto_create_schema: bool = Field(default=False)


@lru_cache
def get_settings() -> Settings:
    return Settings()
