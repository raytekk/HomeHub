from fastapi import Depends, Header, HTTPException, status

from app.config import Settings, get_settings
from app.auth.sessions import session_store
from app.users.models import StoredUser
from app.users.store import UserStore


def get_user_store(settings: Settings = Depends(get_settings)) -> UserStore:
    return UserStore(settings.users_file)


def get_bearer_token(authorization: str | None = Header(default=None)) -> str:
    if not authorization:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="missing authorization header")

    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid authorization header")

    return token


def get_current_user(
    token: str = Depends(get_bearer_token),
    user_store: UserStore = Depends(get_user_store),
) -> StoredUser:
    session = session_store.get_session(token)
    if session is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid or expired session")

    user = user_store.get_by_id(session.user_id)
    if user is None or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="inactive user")

    return user
