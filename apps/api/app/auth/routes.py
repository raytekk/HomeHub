import logging

from fastapi import APIRouter, Depends, HTTPException, Request, status

from app.auth.models import (
    BootstrapAdminRequest,
    BootstrapAdminResponse,
    LoginRequest,
    LoginResponse,
    OtpRequest,
    OtpResponse,
)
from app.auth.otp import create_otp_secret, create_provisioning_uri, create_qr_data_uri, verify_otp
from app.auth.passwords import hash_password, verify_password
from app.auth.rate_limit import auth_rate_limiter
from app.auth.sessions import session_store
from app.config import Settings, get_settings
from app.dependencies import get_bearer_token, get_current_user, get_user_store
from app.notifications.discord import notify_web_login
from app.users.models import StoredUser, UserProfile, UserRole
from app.users.store import UserStore


router = APIRouter(prefix="/auth", tags=["auth"])
logger = logging.getLogger(__name__)


@router.post("/bootstrap-admin", response_model=BootstrapAdminResponse, status_code=status.HTTP_201_CREATED)
def bootstrap_admin(
    payload: BootstrapAdminRequest,
    settings: Settings = Depends(get_settings),
    user_store: UserStore = Depends(get_user_store),
) -> BootstrapAdminResponse:
    if user_store.has_users():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="bootstrap already completed")

    otp_secret = create_otp_secret()
    user = user_store.create_user(
        username=payload.username,
        display_name=payload.display_name,
        password_hash=hash_password(payload.password),
        otp_secret=otp_secret,
        role=UserRole.ADMIN,
        can_access_cameras=payload.can_access_cameras,
    )

    return BootstrapAdminResponse(
        user=user.to_profile(),
        otp_secret=otp_secret,
        otp_provisioning_uri=(provisioning_uri := create_provisioning_uri(
            otp_secret,
            user.username,
            settings.otp_issuer_name,
        )),
        otp_qr_data_uri=create_qr_data_uri(provisioning_uri),
    )


@router.post("/login", response_model=LoginResponse)
def login(
    payload: LoginRequest,
    request: Request,
    settings: Settings = Depends(get_settings),
    user_store: UserStore = Depends(get_user_store),
) -> LoginResponse:
    ip_address = request.client.host if request.client else "unknown"
    rate_limit_key = f"login:{ip_address}:{payload.username.lower()}"
    if auth_rate_limiter.is_locked(rate_limit_key):
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="too many attempts")

    user = user_store.get_by_username(payload.username)
    if user is None or not user.is_active:
        logger.warning("API login failed username=%s reason=unknown_or_inactive", payload.username)
        auth_rate_limiter.register_failure(rate_limit_key, settings.auth_max_attempts, settings.auth_lockout_minutes)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid credentials")

    if not verify_password(payload.password, user.password_hash):
        logger.warning("API login failed username=%s reason=bad_password", payload.username)
        auth_rate_limiter.register_failure(rate_limit_key, settings.auth_max_attempts, settings.auth_lockout_minutes)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid credentials")

    auth_rate_limiter.register_success(rate_limit_key)
    logger.info("API login password accepted username=%s", user.username)
    return LoginResponse(challenge_token=session_store.create_challenge(user.id))


@router.post("/otp", response_model=OtpResponse)
def validate_otp(
    payload: OtpRequest,
    request: Request,
    settings: Settings = Depends(get_settings),
    user_store: UserStore = Depends(get_user_store),
) -> OtpResponse:
    ip_address = request.client.host if request.client else "unknown"
    rate_limit_key = f"otp:{ip_address}"
    if auth_rate_limiter.is_locked(rate_limit_key):
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="too many attempts")

    challenge = session_store.consume_challenge(payload.challenge_token)
    if challenge is None:
        logger.warning("API OTP failed reason=invalid_or_expired_challenge")
        auth_rate_limiter.register_failure(rate_limit_key, settings.auth_max_attempts, settings.auth_lockout_minutes)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid or expired challenge")

    user = user_store.get_by_id(challenge.user_id)
    if user is None or not user.is_active:
        logger.warning("API OTP failed user_id=%s reason=inactive_user", challenge.user_id)
        auth_rate_limiter.register_failure(rate_limit_key, settings.auth_max_attempts, settings.auth_lockout_minutes)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="inactive user")

    if not verify_otp(user.otp_secret, payload.code):
        logger.warning("API OTP failed username=%s reason=bad_code", user.username)
        auth_rate_limiter.register_failure(rate_limit_key, settings.auth_max_attempts, settings.auth_lockout_minutes)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid otp code")

    auth_rate_limiter.register_success(rate_limit_key)
    logger.info("API login success username=%s ip=%s", user.username, request.client.host if request.client else None)
    notify_web_login(settings, user.username, request.client.host if request.client else None)
    return OtpResponse(
        access_token=session_store.create_session(user.id),
        user=user.to_profile(),
    )


@router.get("/me", response_model=UserProfile)
def me(current_user: StoredUser = Depends(get_current_user)) -> UserProfile:
    return current_user.to_profile()


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(token: str = Depends(get_bearer_token)) -> None:
    session_store.delete_session(token)
