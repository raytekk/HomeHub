from enum import StrEnum
from pydantic import BaseModel, Field


class UserRole(StrEnum):
    USER = "user"
    ADMIN = "admin"


class UserProfile(BaseModel):
    id: str
    username: str
    display_name: str
    role: UserRole = UserRole.USER
    can_access_cameras: bool = False
    is_active: bool = True


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=64)
    display_name: str = Field(min_length=1, max_length=120)
    password: str = Field(min_length=12)
    role: UserRole = UserRole.USER
    can_access_cameras: bool = False


class StoredUser(UserProfile):
    password_hash: str
    otp_secret: str
    otp_enabled: bool = True

    def to_profile(self) -> UserProfile:
        return UserProfile(
            id=self.id,
            username=self.username,
            display_name=self.display_name,
            role=self.role,
            can_access_cameras=self.can_access_cameras,
            is_active=self.is_active,
        )
