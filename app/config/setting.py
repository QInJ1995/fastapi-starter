import os
from pathlib import Path
from typing import Literal

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL

ENV_DIR = Path(__file__).resolve().parents[2] / "env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=ENV_DIR / f".env.{os.getenv('ENVIRONMENT', 'dev')}",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_NAME: str = "fastapi-template"
    DEBUG: bool = False
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DATABASE_TYPE: Literal["mysql", "postgres", "sqlite"] | None = None
    DATABASE_HOST: str = "localhost"
    DATABASE_PORT: int = 3306
    DATABASE_USER: str = "root"
    DATABASE_PASSWORD: str = ""
    DATABASE_NAME: str = "app"
    CORS_ORIGINS: str = ""

    @field_validator("DATABASE_TYPE", mode="before")
    @classmethod
    def blank_database(cls, value: object) -> object:
        if value is None or (isinstance(value, str) and not value.strip()):
            return None
        return value

    @property
    def cors_origins(self) -> list[str]:
        raw = self.CORS_ORIGINS.strip()
        if raw == "*":
            return ["*"]
        return [item.strip() for item in raw.split(",") if item.strip()]

    @property
    def ASYNC_DB_URI(self) -> str:
        if self.DATABASE_TYPE == "sqlite":
            name = self.DATABASE_NAME
            if name != ":memory:" and not name.endswith(".db"):
                name = f"{name}.db"
            return f"sqlite+aiosqlite:///{name}"
        driver = "mysql+aiomysql" if self.DATABASE_TYPE == "mysql" else "postgresql+asyncpg"
        query = {"charset": "utf8mb4"} if self.DATABASE_TYPE == "mysql" else {}
        return URL.create(
            driver,
            username=self.DATABASE_USER or None,
            password=self.DATABASE_PASSWORD or None,
            host=self.DATABASE_HOST,
            port=self.DATABASE_PORT,
            database=self.DATABASE_NAME,
            query=query,
        ).render_as_string(hide_password=False)


settings = Settings()
