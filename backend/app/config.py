from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """App config from env. See .env.example."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./mindmap.db"

    # Auth. APP_PASSWORD_HASH is a bcrypt hash of the single login password.
    # Generate: python -c "from passlib.hash import bcrypt; print(bcrypt.hash('yourpw'))"
    app_password_hash: str = ""
    jwt_secret: str = "dev-secret-change-me"
    jwt_algorithm: str = "HS256"
    jwt_expire_hours: int = 720  # 30 days; single-user convenience


@lru_cache
def get_settings() -> Settings:
    return Settings()
