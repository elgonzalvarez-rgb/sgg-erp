from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuración central de SGG cargada desde variables de entorno."""

    ENVIRONMENT: Literal["development", "test", "production"] = "development"
    DEBUG: bool = False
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
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    LOGIN_RATE_LIMIT_ATTEMPTS: int = 5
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
        if self.ENVIRONMENT != "production":
            return
        if len(self.SECRET_KEY) < 48 or self.SECRET_KEY == "cambiar-en-produccion":
            raise RuntimeError("SECRET_KEY de producción debe ser aleatoria y tener al menos 48 caracteres")
        if self.DEBUG:
            raise RuntimeError("DEBUG debe estar desactivado en producción")
        if self.DB_PASSWORD in {"", "postgres", "password"}:
            raise RuntimeError("DB_PASSWORD de producción no puede utilizar un valor predeterminado")
        if not self.cors_origins or "*" in self.cors_origins:
            raise RuntimeError("CORS_ORIGINS debe contener orígenes HTTPS explícitos")
        if any(not origin.startswith("https://") for origin in self.cors_origins):
            raise RuntimeError("Todos los CORS_ORIGINS deben utilizar HTTPS en producción")


@lru_cache
def get_settings() -> Settings:
    config = Settings()
    config.validate_production()
    return config


settings = get_settings()
