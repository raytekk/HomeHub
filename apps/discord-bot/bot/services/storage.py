from pathlib import Path

import discord


def get_extension(filename: str) -> str:
    suffix = Path(filename).suffix.lower().lstrip(".")
    return suffix


def build_stored_path(inbox_dir: Path, original_filename: str) -> Path:
    filename = Path(original_filename).name.strip()
    if not filename:
        filename = "file"

    destination = inbox_dir / filename
    if not destination.exists():
        return destination

    stem = destination.stem
    suffix = destination.suffix
    counter = 1

    while True:
        candidate = inbox_dir / f"{stem} ({counter}){suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


async def save_attachment(attachment: discord.Attachment, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    await attachment.save(destination, use_cached=False)
