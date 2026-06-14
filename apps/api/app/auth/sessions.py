from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
import secrets


@dataclass(frozen=True)
class LoginChallenge:
    user_id: str
    expires_at: datetime


@dataclass(frozen=True)
class Session:
    user_id: str
    expires_at: datetime


class SessionStore:
    def __init__(self) -> None:
        self._challenges: dict[str, LoginChallenge] = {}
        self._sessions: dict[str, Session] = {}

    def create_challenge(self, user_id: str) -> str:
        self._cleanup()
        token = secrets.token_urlsafe(32)
        self._challenges[token] = LoginChallenge(
            user_id=user_id,
            expires_at=datetime.now(UTC) + timedelta(minutes=5),
        )
        return token

    def consume_challenge(self, token: str) -> LoginChallenge | None:
        self._cleanup()
        return self._challenges.pop(token, None)

    def create_session(self, user_id: str) -> str:
        self._cleanup()
        token = secrets.token_urlsafe(48)
        self._sessions[token] = Session(
            user_id=user_id,
            expires_at=datetime.now(UTC) + timedelta(hours=8),
        )
        return token

    def get_session(self, token: str) -> Session | None:
        self._cleanup()
        return self._sessions.get(token)

    def delete_session(self, token: str) -> None:
        self._sessions.pop(token, None)

    def _cleanup(self) -> None:
        now = datetime.now(UTC)
        self._challenges = {
            token: challenge
            for token, challenge in self._challenges.items()
            if challenge.expires_at > now
        }
        self._sessions = {
            token: session
            for token, session in self._sessions.items()
            if session.expires_at > now
        }


session_store = SessionStore()
