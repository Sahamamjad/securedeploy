"""Application configuration loaded from environment variables."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Server and security-related settings."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Database
    database_url: str = "sqlite:///./securedeploy.db"

    # CORS: comma-separated origins in production
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000"

    # Git clone: bounded time prevents hung scans (DoS mitigation).
    clone_timeout_seconds: int = 120

    # Skip cloning if extracted repo exceeds this (bytes). Mitigates disk exhaustion.
    max_repo_size_bytes: int = 50 * 1024 * 1024  # 50 MB

    # Optional shallow clone depth — limits history size without executing repo code.
    git_clone_depth: int = 1

    service_name: str = "SecureDeploy API"


def get_settings() -> Settings:
    return Settings()
