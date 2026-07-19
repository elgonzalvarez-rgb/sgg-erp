from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuración central de SGG cargada desde variables de entorno."""

    ENVIRONMENT: Literal["development", "test", "production"] = "development"
    DEBUG: bool = True
    APP_NAME: str = "SGG ERP"
    APP_VERSION: str = "2.1.5"
    API_PREFIX: str = ""

    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_NAME: str = "sgg"
    DB_USER: str = "postgres"
    DB_PASSWORD: str = Field(default="postgres", repr=False)
    DB_ECHO: bool = False
    DB_POOL_SIZE: int = 10
    DB_MAX_OVERFLOW: int = 20

    SECRET_KEY: str = Field(default="cambiar-en-produccion", repr=False)
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480
    LOGIN_RATE_LIMIT_ATTEMPTS: int = 10
    LOGIN_RATE_LIMIT_WINDOW_SECONDS: int = 300

    CORS_ORIGINS: str = "http://localhost:5173"
    APP_TIMEZONE: str = "America/Santiago"

    SMTP_HOST: str = "smtp.office365.com"
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = Field(default="", repr=False)
    SMTP_FROM: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    @property
    def database_url(self) -> str:
        return (
            f"postgresql+psycopg://{self.DB_USER}:{self.DB_PASSWORD}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
        )

    def validate_production(self) -> None:
        if self.ENVIRONMENT == "production" and self.SECRET_KEY == "cambiar-en-produccion":
            raise RuntimeError("SECRET_KEY debe configurarse en producción")


@lru_cache
def get_settings() -> Settings:
    config = Settings()
    config.validate_production()
    return config


settings = get_settings()
