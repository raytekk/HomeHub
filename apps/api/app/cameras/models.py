from pydantic import BaseModel


class Camera(BaseModel):
    id: str
    name: str
    enabled: bool = True
    snapshot_url: str | None = None
    stream_url: str | None = None
    location: str | None = None
