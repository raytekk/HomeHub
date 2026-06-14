from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from fastapi.responses import FileResponse

from app.config import Settings, get_settings
from app.dependencies import get_current_user
from app.files.models import (
    CreateFolderRequest,
    DeleteRequest,
    DeleteResponse,
    FileListResponse,
    RenameRequest,
    RenameResponse,
    UploadResponse,
)
from app.files.security import UnsafePathError, relative_display_path
from app.files.service import (
    create_folder,
    delete_entry,
    file_response_path,
    get_upload_destination,
    get_user_root,
    list_directory,
    rename_entry,
    save_upload,
)
from app.users.models import StoredUser


router = APIRouter(prefix="/files", tags=["files"])


def current_user_root(
    current_user: StoredUser = Depends(get_current_user),
    settings: Settings = Depends(get_settings),
) -> Path:
    return get_user_root(settings.family_files_dir, current_user.username)


def translate_file_error(exc: Exception) -> HTTPException:
    if isinstance(exc, UnsafePathError):
        return HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
    if isinstance(exc, FileNotFoundError):
        return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))
    if isinstance(exc, (NotADirectoryError, IsADirectoryError, FileExistsError)):
        return HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc))
    if isinstance(exc, PermissionError):
        return HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc))
    return HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="file operation failed")


@router.get("", response_model=FileListResponse)
def list_root(user_root: Path = Depends(current_user_root)) -> FileListResponse:
    return list_files(".", user_root)


@router.get("/list", response_model=FileListResponse)
def list_files(path: str = ".", user_root: Path = Depends(current_user_root)) -> FileListResponse:
    try:
        current_path, items = list_directory(user_root, path)
    except Exception as exc:
        raise translate_file_error(exc) from exc
    return FileListResponse(current_path=current_path, items=items)


@router.post("/folder", response_model=FileListResponse, status_code=status.HTTP_201_CREATED)
def create_user_folder(
    payload: CreateFolderRequest,
    user_root: Path = Depends(current_user_root),
) -> FileListResponse:
    try:
        folder = create_folder(user_root, payload.parent_path, payload.folder_name)
        current_path, items = list_directory(user_root, relative_display_path(user_root, folder.parent))
    except Exception as exc:
        raise translate_file_error(exc) from exc
    return FileListResponse(current_path=current_path, items=items)


@router.post("/upload", response_model=UploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_file(
    parent_path: str = Form("."),
    file: UploadFile = File(...),
    user_root: Path = Depends(current_user_root),
    settings: Settings = Depends(get_settings),
) -> UploadResponse:
    try:
        destination = get_upload_destination(user_root, parent_path, file.filename or "file")
        if destination.exists():
            raise FileExistsError("file already exists")

        size = await save_upload(file, destination)
        max_size = settings.max_web_upload_size_mb * 1024 * 1024
        if size > max_size:
            destination.unlink(missing_ok=True)
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"file exceeds max size of {settings.max_web_upload_size_mb} MB",
            )
    except HTTPException:
        raise
    except Exception as exc:
        raise translate_file_error(exc) from exc

    return UploadResponse(
        path=relative_display_path(user_root, destination),
        name=destination.name,
        size=size,
    )


@router.get("/download")
def download_file(path: str, user_root: Path = Depends(current_user_root)) -> FileResponse:
    try:
        target = file_response_path(user_root, path)
    except Exception as exc:
        raise translate_file_error(exc) from exc
    return FileResponse(target, filename=target.name)


@router.patch("/rename", response_model=RenameResponse)
def rename_user_entry(
    payload: RenameRequest,
    user_root: Path = Depends(current_user_root),
) -> RenameResponse:
    try:
        old_path = payload.source_path
        target = rename_entry(user_root, old_path, payload.new_name)
    except Exception as exc:
        raise translate_file_error(exc) from exc

    return RenameResponse(
        old_path=old_path,
        new_path=relative_display_path(user_root, target),
    )


@router.delete("/delete", response_model=DeleteResponse)
def delete_user_entry(
    payload: DeleteRequest,
    user_root: Path = Depends(current_user_root),
) -> DeleteResponse:
    try:
        delete_entry(user_root, payload.path)
    except Exception as exc:
        raise translate_file_error(exc) from exc
    return DeleteResponse(deleted_path=payload.path)
