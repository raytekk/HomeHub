from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    app_name: str = "HomeHub API"
    app_env: str = "dev"
    storage_root: Path = PROJECT_ROOT / "storage"
    family_files_dir: Path = PROJECT_ROOT / "storage" / "family-files"
    users_file: Path = PROJECT_ROOT / "data" / "users.json"
    cameras_file: Path = PROJECT_ROOT / "config" / "cameras.json"
    api_log_file: Path = PROJECT_ROOT / "logs" / "api.log"
    otp_issuer_name: str = "HomeHub"
    max_web_upload_size_mb: int = 1024
    web_cookie_secure: bool = False
    auth_max_attempts: int = 5
    auth_lockout_minutes: int = 10

    discord_token: str = ""
    discord_channel_login_logs_id: str = ""

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
