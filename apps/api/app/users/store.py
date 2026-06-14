from pathlib import Path
import json
import secrets
from threading import Lock

from app.users.models import StoredUser, UserRole


class UserStore:
    def __init__(self, users_file: Path) -> None:
        self.users_file = users_file
        self._lock = Lock()

    def list_users(self) -> list[StoredUser]:
        with self._lock:
            return self._read_users()

    def has_users(self) -> bool:
        return len(self.list_users()) > 0

    def get_by_username(self, username: str) -> StoredUser | None:
        normalized_username = username.strip().lower()
        for user in self.list_users():
            if user.username.lower() == normalized_username:
                return user
        return None

    def get_by_id(self, user_id: str) -> StoredUser | None:
        for user in self.list_users():
            if user.id == user_id:
                return user
        return None

    def create_user(
        self,
        username: str,
        display_name: str,
        password_hash: str,
        otp_secret: str,
        role: UserRole = UserRole.USER,
        can_access_cameras: bool = False,
    ) -> StoredUser:
        with self._lock:
            users = self._read_users()
            normalized_username = username.strip().lower()
            if any(user.username.lower() == normalized_username for user in users):
                raise ValueError("username already exists")

            user = StoredUser(
                id=secrets.token_urlsafe(16),
                username=normalized_username,
                display_name=display_name.strip(),
                password_hash=password_hash,
                role=role,
                can_access_cameras=can_access_cameras,
                otp_secret=otp_secret,
                otp_enabled=True,
                is_active=True,
            )
            users.append(user)
            self._write_users(users)
            return user

    def update_user(
        self,
        user_id: str,
        display_name: str,
        role: UserRole,
        can_access_cameras: bool,
        is_active: bool,
    ) -> StoredUser:
        with self._lock:
            users = self._read_users()
            for index, user in enumerate(users):
                if user.id == user_id:
                    updated_user = user.model_copy(
                        update={
                            "display_name": display_name.strip(),
                            "role": role,
                            "can_access_cameras": can_access_cameras,
                            "is_active": is_active,
                        }
                    )
                    users[index] = updated_user
                    self._write_users(users)
                    return updated_user

        raise ValueError("user not found")

    def delete_user(self, user_id: str) -> None:
        with self._lock:
            users = self._read_users()
            remaining_users = [user for user in users if user.id != user_id]
            if len(remaining_users) == len(users):
                raise ValueError("user not found")
            self._write_users(remaining_users)

    def update_password(self, user_id: str, password_hash: str) -> StoredUser:
        return self._patch_user(user_id, {"password_hash": password_hash})

    def update_otp_secret(self, user_id: str, otp_secret: str) -> StoredUser:
        return self._patch_user(user_id, {"otp_secret": otp_secret, "otp_enabled": True})

    def _patch_user(self, user_id: str, values: dict) -> StoredUser:
        with self._lock:
            users = self._read_users()
            for index, user in enumerate(users):
                if user.id == user_id:
                    updated_user = user.model_copy(update=values)
                    users[index] = updated_user
                    self._write_users(users)
                    return updated_user

        raise ValueError("user not found")

    def _read_users(self) -> list[StoredUser]:
        if not self.users_file.exists():
            return []

        with self.users_file.open("r", encoding="utf-8") as file:
            data = json.load(file)

        return [StoredUser.model_validate(item) for item in data.get("users", [])]

    def _write_users(self, users: list[StoredUser]) -> None:
        self.users_file.parent.mkdir(parents=True, exist_ok=True)
        data = {"users": [user.model_dump() for user in users]}
        with self.users_file.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=2)
