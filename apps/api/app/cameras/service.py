from pathlib import Path
import json

from app.cameras.models import Camera


def load_cameras(cameras_file: Path) -> list[Camera]:
    if not cameras_file.exists():
        return []

    with cameras_file.open("r", encoding="utf-8") as file:
        data = json.load(file)

    return [
        Camera.model_validate(item)
        for item in data.get("cameras", [])
        if item.get("enabled", True)
    ]
