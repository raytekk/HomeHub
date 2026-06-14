from pathlib import Path
import re


class UnsafePathError(ValueError):
    pass


SAFE_NAME_PATTERN = re.compile(r"^[^\\/:\*\?\"<>\|]+$")


def resolve_user_path(user_root: Path, requested_path: str | None) -> Path:
    relative_path = requested_path or "."
    target = (user_root / relative_path).resolve()
    root = user_root.resolve()

    if target != root and root not in target.parents:
        raise UnsafePathError("path escapes user root")

    return target


def validate_entry_name(name: str) -> str:
    cleaned = name.strip()
    if not cleaned:
        raise UnsafePathError("empty name")

    if cleaned in {".", ".."}:
        raise UnsafePathError("invalid name")

    if not SAFE_NAME_PATTERN.match(cleaned):
        raise UnsafePathError("name contains forbidden characters")

    return cleaned


def relative_display_path(user_root: Path, target: Path) -> str:
    relative = target.resolve().relative_to(user_root.resolve())
    value = relative.as_posix()
    return "." if value == "." else value
