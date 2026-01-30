

from typing import Dict
import os

Settings = None

try:
 
    from pydantic_settings import BaseSettings as _BaseSettings

    class Settings(_BaseSettings):
        DATABASE_URL: str = os.getenv(
            "DATABASE_URL", "postgresql://postgres:senha@localhost:5432/blog_db"
        )
        APP_NAME: str = os.getenv("APP_NAME", "Blog API com DAO e SPs")
        DEBUG: bool = bool(os.getenv("DEBUG", "True").lower() in ("1", "true", "yes"))

        model_config: Dict = {"env_file": ".env", "env_file_encoding": "utf-8"}

except Exception:
    try:
        # pydantic v1 fallback
        from pydantic import BaseSettings as _BaseSettings

        class Settings(_BaseSettings):
            DATABASE_URL: str = "postgresql://postgres:senha@localhost:5432/blog_db"
            APP_NAME: str = "Blog API com DAO e SPs"
            DEBUG: bool = True

            class Config:
                env_file = ".env"
                env_file_encoding = "utf-8"

    except Exception:
        # última alternativa: objeto simples lendo do ambiente
        class Settings:
            DATABASE_URL: str = os.getenv(
                "DATABASE_URL", "postgresql://postgres:senha@localhost:5432/blog_db"
            )
            APP_NAME: str = os.getenv("APP_NAME", "Blog API com DAO e SPs")
            DEBUG: bool = bool(os.getenv("DEBUG", "True").lower() in ("1", "true", "yes"))


settings = Settings()

