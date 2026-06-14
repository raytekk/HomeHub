from dataclasses import dataclass
from pathlib import Path
from typing import Iterable
import os

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[3]
ENV_FILE = PROJECT_ROOT / ".env"


def _parse_int(value: str, name: str) -> int:
    try:
        return int(value)
    except ValueError as exc:
        raise ValueError(f"{name} must be a numeric Discord ID") from exc


def _parse_id_list(value: str) -> set[int]:
    ids: set[int] = set()
    for item in value.split(","):
        item = item.strip()
        if item:
            ids.add(_parse_int(item, "DISCORD_ALLOWED_USER_IDS"))
    return ids


def _parse_extensions(value: str) -> set[str]:
    extensions: set[str] = set()
    for item in value.split(","):
        item = item.strip().lower().lstrip(".")
        if item:
            extensions.add(item)
    return extensions


def _require(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


@dataclass(frozen=True)
class Settings:
    discord_token: str
    guild_id: int
    allowed_user_ids: set[int]
    file_deposit_channel_id: int
    wol_channel_id: int
    discord_inbox_dir: Path
    discord_bot_log_file: Path
    wol_machines_file: Path
    max_discord_file_size_mb: int
    allowed_discord_extensions: set[str]

    @property
    def max_discord_file_size_bytes(self) -> int:
        return self.max_discord_file_size_mb * 1024 * 1024


def load_settings() -> Settings:
    load_dotenv(ENV_FILE)

    allowed_user_ids = _parse_id_list(_require("DISCORD_ALLOWED_USER_IDS"))
    if not allowed_user_ids:
        raise RuntimeError("DISCORD_ALLOWED_USER_IDS must contain at least one Discord user ID")

    inbox_dir = Path(_require("DISCORD_INBOX_DIR")).expanduser()
    if not inbox_dir.is_absolute():
        inbox_dir = (PROJECT_ROOT / inbox_dir).resolve()

    log_file = Path(os.getenv("DISCORD_BOT_LOG_FILE", str(PROJECT_ROOT / "logs" / "discord-bot.log"))).expanduser()
    if not log_file.is_absolute():
        log_file = (PROJECT_ROOT / log_file).resolve()

    wol_machines_file = Path(os.getenv("WOL_MACHINES_FILE", str(PROJECT_ROOT / "config" / "wol_machines.json"))).expanduser()
    if not wol_machines_file.is_absolute():
        wol_machines_file = (PROJECT_ROOT / wol_machines_file).resolve()

    return Settings(
        discord_token=_require("DISCORD_TOKEN"),
        guild_id=_parse_int(_require("DISCORD_GUILD_ID"), "DISCORD_GUILD_ID"),
        allowed_user_ids=allowed_user_ids,
        file_deposit_channel_id=_parse_int(
            _require("DISCORD_CHANNEL_FILE_DEPOSIT_ID"),
            "DISCORD_CHANNEL_FILE_DEPOSIT_ID",
        ),
        wol_channel_id=_parse_int(_require("DISCORD_CHANNEL_WOL_ID"), "DISCORD_CHANNEL_WOL_ID"),
        discord_inbox_dir=inbox_dir,
        discord_bot_log_file=log_file,
        wol_machines_file=wol_machines_file,
        max_discord_file_size_mb=int(os.getenv("MAX_DISCORD_FILE_SIZE_MB", "25")),
        allowed_discord_extensions=_parse_extensions(
            os.getenv("ALLOWED_DISCORD_EXTENSIONS", "pdf,png,jpg,jpeg,txt,doc,docx,xls,xlsx,zip")
        ),
    )


def format_ids(ids: Iterable[int]) -> str:
    return ", ".join(str(item) for item in sorted(ids))
