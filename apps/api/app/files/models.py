from enum import StrEnum
from pydantic import BaseModel


class FileItemType(StrEnum):
    FILE = "file"
    DIRECTORY = "directory"


class FileItem(BaseModel):
    name: str
    path: str
    type: FileItemType
    size: int | None = None


class FileListResponse(BaseModel):
    current_path: str
    items: list[FileItem]


class UploadResponse(BaseModel):
    path: str
    name: str
    size: int


class RenameResponse(BaseModel):
    old_path: str
    new_path: str


class DeleteResponse(BaseModel):
    deleted_path: str


class RenameRequest(BaseModel):
    source_path: str
    new_name: str


class CreateFolderRequest(BaseModel):
    parent_path: str = "."
    folder_name: str


class DeleteRequest(BaseModel):
    path: str
