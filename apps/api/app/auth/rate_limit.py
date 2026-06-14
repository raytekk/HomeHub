from dataclasses import dataclass
from datetime import UTC, datetime, timedelta


@dataclass
class AttemptState:
    failures: int = 0
    locked_until: datetime | None = None


class AuthRateLimiter:
    def __init__(self) -> None:
        self._attempts: dict[str, AttemptState] = {}

    def is_locked(self, key: str) -> bool:
        state = self._attempts.get(key)
        if state is None or state.locked_until is None:
            return False

        if state.locked_until <= datetime.now(UTC):
            self._attempts.pop(key, None)
            return False

        return True

    def register_failure(self, key: str, max_attempts: int, lockout_minutes: int) -> None:
        state = self._attempts.setdefault(key, AttemptState())
        state.failures += 1

        if state.failures >= max_attempts:
            state.locked_until = datetime.now(UTC) + timedelta(minutes=lockout_minutes)

    def register_success(self, key: str) -> None:
        self._attempts.pop(key, None)


auth_rate_limiter = AuthRateLimiter()
