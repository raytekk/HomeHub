from pathlib import Path

from fastapi import UploadFile

from app.files.models import FileItem, FileItemType
from app.files.security import relative_display_path, resolve_user_path, validate_entry_name


def get_user_root(family_files_dir: Path, username: str) -> Path:
    user_root = family_files_dir / username
    user_root.mkdir(parents=True, exist_ok=True)
    return user_root


def list_directory(user_root: Path, requested_path: str | None) -> tuple[str, list[FileItem]]:
    directory = resolve_user_path(user_root, requested_path)
    if not directory.exists():
        raise FileNotFoundError("directory not found")
    if not directory.is_dir():
        raise NotADirectoryError("path is not a directory")

    items: list[FileItem] = []
    for item in sorted(directory.iterdir(), key=lambda path: (path.is_file(), path.name.lower())):
        item_type = FileItemType.DIRECTORY if item.is_dir() else FileItemType.FILE
        items.append(
            FileItem(
                name=item.name,
                path=relative_display_path(user_root, item),
                type=item_type,
                size=item.stat().st_size if item.is_file() else None,
            )
        )

    return relative_display_path(user_root, directory), items


def create_folder(user_root: Path, parent_path: str, folder_name: str) -> Path:
    parent = resolve_user_path(user_root, parent_path)
    if not parent.exists():
        raise FileNotFoundError("parent directory not found")
    if not parent.is_dir():
        raise NotADirectoryError("parent path is not a directory")

    safe_name = validate_entry_name(folder_name)
    target = resolve_user_path(user_root, str(parent.relative_to(user_root) / safe_name))
    target.mkdir()
    return target


def get_upload_destination(user_root: Path, parent_path: str, filename: str) -> Path:
    parent = resolve_user_path(user_root, parent_path)
    if not parent.exists():
        raise FileNotFoundError("parent directory not found")
    if not parent.is_dir():
        raise NotADirectoryError("parent path is not a directory")

    safe_name = validate_entry_name(filename)
    return resolve_user_path(user_root, str(parent.relative_to(user_root) / safe_name))


async def save_upload(upload_file: UploadFile, destination: Path) -> int:
    destination.parent.mkdir(parents=True, exist_ok=True)
    size = 0
    with destination.open("wb") as output:
        while chunk := await upload_file.read(1024 * 1024):
            size += len(chunk)
            output.write(chunk)
    return size


def rename_entry(user_root: Path, source_path: str, new_name: str) -> Path:
    source = resolve_user_path(user_root, source_path)
    if not source.exists():
        raise FileNotFoundError("source path not found")

    safe_name = validate_entry_name(new_name)
    target = source.with_name(safe_name)
    target = resolve_user_path(user_root, str(target.relative_to(user_root)))
    source.rename(target)
    return target


def delete_entry(user_root: Path, requested_path: str) -> None:
    target = resolve_user_path(user_root, requested_path)
    if not target.exists():
        raise FileNotFoundError("path not found")

    if target == user_root.resolve():
        raise PermissionError("cannot delete user root")

    if target.is_dir():
        target.rmdir()
        return

    target.unlink()


def file_response_path(user_root: Path, requested_path: str) -> Path:
    target = resolve_user_path(user_root, requested_path)
    if not target.exists():
        raise FileNotFoundError("file not found")
    if not target.is_file():
        raise IsADirectoryError("path is not a file")
    return target
