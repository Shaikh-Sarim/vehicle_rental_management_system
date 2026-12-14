from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Vehicle Rental Management System"
    app_env: str = "development"
    database_url: str = "sqlite:///./vrms.db"
    test_database_url: str = "sqlite:///./vrms_test.db"
    secret_key: str = "development-only-secret-change-before-production"
    seed_password: str | None = None
    cookie_secure: bool = False
    cookie_samesite: str = "lax"
    cors_origins: str = "http://localhost:8000"
    log_level: str = "INFO"


@lru_cache
def get_settings() -> Settings:
    return Settings()
