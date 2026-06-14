from pathlib import Path
import logging

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, Response, UploadFile, status
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from app.auth.otp import create_otp_secret, create_provisioning_uri, create_qr_data_uri, verify_otp
from app.auth.passwords import hash_password, verify_password
from app.auth.rate_limit import auth_rate_limiter
from app.auth.sessions import session_store
from app.config import Settings, get_settings
from app.cameras.service import load_cameras
from app.dependencies import get_user_store
from app.files.security import relative_display_path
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
from app.users.models import StoredUser, UserRole
from app.users.store import UserStore
from app.notifications.discord import notify_web_login


COOKIE_SESSION = "homehub_session"
COOKIE_CHALLENGE = "homehub_challenge"
TEMPLATES_DIR = Path(__file__).resolve().parent / "templates"

router = APIRouter(tags=["web"])
templates = Jinja2Templates(directory=TEMPLATES_DIR)
logger = logging.getLogger(__name__)


def redirect(path: str) -> RedirectResponse:
    return RedirectResponse(path, status_code=status.HTTP_303_SEE_OTHER)


def get_web_user(
    request: Request,
    user_store: UserStore = Depends(get_user_store),
) -> StoredUser:
    token = request.cookies.get(COOKIE_SESSION)
    if not token:
        raise HTTPException(status_code=status.HTTP_303_SEE_OTHER, headers={"Location": "/login"})

    session = session_store.get_session(token)
    if session is None:
        raise HTTPException(status_code=status.HTTP_303_SEE_OTHER, headers={"Location": "/login"})

    user = user_store.get_by_id(session.user_id)
    if user is None or not user.is_active:
        raise HTTPException(status_code=status.HTTP_303_SEE_OTHER, headers={"Location": "/login"})

    return user


def render_error(request: Request, template: str, message: str, status_code: int = 400) -> HTMLResponse:
    return templates.TemplateResponse(
        request,
        template,
        {"error": message},
        status_code=status_code,
    )


def file_error_message(exc: Exception) -> str:
    return str(exc) or "Operation fichier impossible"


def require_admin(user: StoredUser) -> None:
    if user.role != UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="admin role required")


def require_camera_access(user: StoredUser) -> None:
    if not user.can_access_cameras:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="camera access required")


@router.get("/", response_class=HTMLResponse)
def root() -> RedirectResponse:
    return redirect("/home")


@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(request, "login.html", {"error": None})


@router.post("/login", response_class=HTMLResponse)
def login_submit(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    settings: Settings = Depends(get_settings),
    user_store: UserStore = Depends(get_user_store),
) -> Response:
    ip_address = request.client.host if request.client else "unknown"
    rate_limit_key = f"web-login:{ip_address}:{username.lower()}"
    if auth_rate_limiter.is_locked(rate_limit_key):
        return render_error(request, "login.html", "Trop de tentatives. Reessaie plus tard.", 429)

    user = user_store.get_by_username(username)
    if user is None or not user.is_active or not verify_password(password, user.password_hash):
        logger.warning("Web login failed username=%s ip=%s", username, request.client.host if request.client else None)
        auth_rate_limiter.register_failure(rate_limit_key, settings.auth_max_attempts, settings.auth_lockout_minutes)
        return render_error(request, "login.html", "Identifiant ou mot de passe incorrect.", 401)

    auth_rate_limiter.register_success(rate_limit_key)
    logger.info("Web login password accepted username=%s ip=%s", user.username, request.client.host if request.client else None)
    response = redirect("/otp")
    response.set_cookie(
        COOKIE_CHALLENGE,
        session_store.create_challenge(user.id),
        httponly=True,
        samesite="lax",
        max_age=300,
        secure=settings.web_cookie_secure,
    )
    return response


@router.get("/otp", response_class=HTMLResponse)
def otp_page(request: Request) -> HTMLResponse:
    if not request.cookies.get(COOKIE_CHALLENGE):
        return redirect("/login")
    return templates.TemplateResponse(request, "otp.html", {"error": None})


@router.post("/otp", response_class=HTMLResponse)
def otp_submit(
    request: Request,
    code: str = Form(...),
    settings: Settings = Depends(get_settings),
    user_store: UserStore = Depends(get_user_store),
) -> Response:
    ip_address = request.client.host if request.client else "unknown"
    rate_limit_key = f"web-otp:{ip_address}"
    if auth_rate_limiter.is_locked(rate_limit_key):
        return render_error(request, "otp.html", "Trop de tentatives. Reessaie plus tard.", 429)

    challenge_token = request.cookies.get(COOKIE_CHALLENGE)
    if not challenge_token:
        return redirect("/login")

    challenge = session_store.consume_challenge(challenge_token)
    if challenge is None:
        logger.warning("Web OTP failed reason=expired_challenge ip=%s", request.client.host if request.client else None)
        auth_rate_limiter.register_failure(rate_limit_key, settings.auth_max_attempts, settings.auth_lockout_minutes)
        return render_error(request, "otp.html", "Session OTP expiree. Reconnecte-toi.", 401)

    user = user_store.get_by_id(challenge.user_id)
    if user is None or not user.is_active or not verify_otp(user.otp_secret, code):
        logger.warning("Web OTP failed user_id=%s ip=%s", challenge.user_id, request.client.host if request.client else None)
        auth_rate_limiter.register_failure(rate_limit_key, settings.auth_max_attempts, settings.auth_lockout_minutes)
        return render_error(request, "otp.html", "Code OTP incorrect. Reconnecte-toi pour reessayer.", 401)

    auth_rate_limiter.register_success(rate_limit_key)
    logger.info("Web login success username=%s ip=%s", user.username, request.client.host if request.client else None)
    notify_web_login(settings, user.username, request.client.host if request.client else None)
    response = redirect("/home")
    response.delete_cookie(COOKIE_CHALLENGE)
    response.set_cookie(
        COOKIE_SESSION,
        session_store.create_session(user.id),
        httponly=True,
        samesite="lax",
        max_age=8 * 60 * 60,
        secure=settings.web_cookie_secure,
    )
    return response


@router.post("/logout")
def logout(request: Request) -> RedirectResponse:
    token = request.cookies.get(COOKIE_SESSION)
    if token:
        session_store.delete_session(token)
    response = redirect("/login")
    response.delete_cookie(COOKIE_SESSION)
    response.delete_cookie(COOKIE_CHALLENGE)
    return response


@router.get("/home", response_class=HTMLResponse)
def home_page(request: Request, current_user: StoredUser = Depends(get_web_user)) -> HTMLResponse:
    return templates.TemplateResponse(
        request,
        "home.html",
        {
            "user": current_user,
            "is_admin": current_user.role == UserRole.ADMIN,
        },
    )


@router.get("/web/files", response_class=HTMLResponse)
def files_page(
    request: Request,
    path: str = ".",
    current_user: StoredUser = Depends(get_web_user),
    settings: Settings = Depends(get_settings),
) -> HTMLResponse:
    user_root = get_user_root(settings.family_files_dir, current_user.username)
    try:
        current_path, items = list_directory(user_root, path)
    except Exception as exc:
        current_path, items = ".", []
        return templates.TemplateResponse(
            request,
            "files.html",
            {
                "user": current_user,
                "current_path": current_path,
                "parent_path": ".",
                "items": items,
                "error": file_error_message(exc),
            },
            status_code=400,
        )

    parent_path = "."
    if current_path != ".":
        parent = Path(current_path).parent.as_posix()
        parent_path = "." if parent == "." else parent

    return templates.TemplateResponse(
        request,
        "files.html",
        {
            "user": current_user,
            "current_path": current_path,
            "parent_path": parent_path,
            "items": items,
            "error": None,
        },
    )


@router.get("/web/cameras", response_class=HTMLResponse)
def cameras_page(
    request: Request,
    current_user: StoredUser = Depends(get_web_user),
    settings: Settings = Depends(get_settings),
) -> HTMLResponse:
    require_camera_access(current_user)
    return templates.TemplateResponse(
        request,
        "cameras.html",
        {
            "user": current_user,
            "cameras": load_cameras(settings.cameras_file),
        },
    )


@router.post("/web/files/folder")
def web_create_folder(
    parent_path: str = Form("."),
    folder_name: str = Form(...),
    current_user: StoredUser = Depends(get_web_user),
    settings: Settings = Depends(get_settings),
) -> RedirectResponse:
    user_root = get_user_root(settings.family_files_dir, current_user.username)
    create_folder(user_root, parent_path, folder_name)
    return redirect(f"/web/files?path={parent_path}")


@router.post("/web/files/upload")
async def web_upload_file(
    parent_path: str = Form("."),
    file: UploadFile = File(...),
    current_user: StoredUser = Depends(get_web_user),
    settings: Settings = Depends(get_settings),
) -> RedirectResponse:
    user_root = get_user_root(settings.family_files_dir, current_user.username)
    destination = get_upload_destination(user_root, parent_path, file.filename or "file")
    if destination.exists():
        raise HTTPException(status_code=409, detail="file already exists")

    size = await save_upload(file, destination)
    max_size = settings.max_web_upload_size_mb * 1024 * 1024
    if size > max_size:
        destination.unlink(missing_ok=True)
        raise HTTPException(status_code=413, detail="file too large")

    return redirect(f"/web/files?path={parent_path}")


@router.get("/web/files/download")
def web_download_file(
    path: str,
    current_user: StoredUser = Depends(get_web_user),
    settings: Settings = Depends(get_settings),
) -> FileResponse:
    user_root = get_user_root(settings.family_files_dir, current_user.username)
    target = file_response_path(user_root, path)
    return FileResponse(target, filename=target.name)


@router.post("/web/files/rename")
def web_rename_entry(
    source_path: str = Form(...),
    new_name: str = Form(...),
    current_user: StoredUser = Depends(get_web_user),
    settings: Settings = Depends(get_settings),
) -> RedirectResponse:
    user_root = get_user_root(settings.family_files_dir, current_user.username)
    target = rename_entry(user_root, source_path, new_name)
    parent_path = relative_display_path(user_root, target.parent)
    return redirect(f"/web/files?path={parent_path}")


@router.post("/web/files/delete")
def web_delete_entry(
    path: str = Form(...),
    current_path: str = Form("."),
    current_user: StoredUser = Depends(get_web_user),
    settings: Settings = Depends(get_settings),
) -> RedirectResponse:
    user_root = get_user_root(settings.family_files_dir, current_user.username)
    delete_entry(user_root, path)
    return redirect(f"/web/files?path={current_path}")


@router.get("/web/admin", response_class=HTMLResponse)
def admin_page(
    request: Request,
    current_user: StoredUser = Depends(get_web_user),
    user_store: UserStore = Depends(get_user_store),
) -> HTMLResponse:
    require_admin(current_user)
    return templates.TemplateResponse(
        request,
        "admin.html",
        {
            "user": current_user,
            "users": user_store.list_users(),
            "roles": [UserRole.USER, UserRole.ADMIN],
            "created_user": None,
            "created_otp_secret": None,
            "created_otp_uri": None,
            "created_otp_qr": None,
            "error": None,
        },
    )


@router.post("/web/admin/users", response_class=HTMLResponse)
def admin_create_user(
    request: Request,
    username: str = Form(...),
    display_name: str = Form(...),
    password: str = Form(...),
    role: UserRole = Form(UserRole.USER),
    can_access_cameras: str | None = Form(None),
    current_user: StoredUser = Depends(get_web_user),
    user_store: UserStore = Depends(get_user_store),
    settings: Settings = Depends(get_settings),
) -> HTMLResponse:
    require_admin(current_user)
    try:
        otp_secret = create_otp_secret()
        created_user = user_store.create_user(
            username=username,
            display_name=display_name,
            password_hash=hash_password(password),
            otp_secret=otp_secret,
            role=role,
            can_access_cameras=can_access_cameras == "on",
        )
    except Exception as exc:
        return templates.TemplateResponse(
            request,
            "admin.html",
            {
                "user": current_user,
                "users": user_store.list_users(),
                "roles": [UserRole.USER, UserRole.ADMIN],
                "created_user": None,
                "created_otp_secret": None,
                "created_otp_uri": None,
                "created_otp_qr": None,
                "error": str(exc),
            },
            status_code=400,
        )

    return templates.TemplateResponse(
        request,
        "admin.html",
        {
            "user": current_user,
            "users": user_store.list_users(),
            "roles": [UserRole.USER, UserRole.ADMIN],
            "created_user": created_user,
            "created_otp_secret": otp_secret,
            "created_otp_uri": (provisioning_uri := create_provisioning_uri(otp_secret, created_user.username, settings.otp_issuer_name)),
            "created_otp_qr": create_qr_data_uri(provisioning_uri),
            "error": None,
        },
        status_code=201,
    )


@router.post("/web/admin/users/update")
def admin_update_user(
    user_id: str = Form(...),
    display_name: str = Form(...),
    role: UserRole = Form(...),
    can_access_cameras: str | None = Form(None),
    is_active: str | None = Form(None),
    current_user: StoredUser = Depends(get_web_user),
    user_store: UserStore = Depends(get_user_store),
) -> RedirectResponse:
    require_admin(current_user)
    target_user = user_store.get_by_id(user_id)
    if target_user is None:
        raise HTTPException(status_code=404, detail="user not found")

    next_is_active = is_active == "on"
    if target_user.id == current_user.id:
        next_is_active = True
        role = UserRole.ADMIN

    user_store.update_user(
        user_id=user_id,
        display_name=display_name,
        role=role,
        can_access_cameras=can_access_cameras == "on",
        is_active=next_is_active,
    )
    return redirect("/web/admin")


@router.post("/web/admin/users/delete")
def admin_delete_user(
    user_id: str = Form(...),
    current_user: StoredUser = Depends(get_web_user),
    user_store: UserStore = Depends(get_user_store),
) -> RedirectResponse:
    require_admin(current_user)
    if user_id == current_user.id:
        raise HTTPException(status_code=400, detail="cannot delete current user")

    user_store.delete_user(user_id)
    logger.info("Admin deleted user admin=%s deleted_user_id=%s", current_user.username, user_id)
    return redirect("/web/admin")


@router.post("/web/admin/users/password")
def admin_change_user_password(
    user_id: str = Form(...),
    password: str = Form(...),
    current_user: StoredUser = Depends(get_web_user),
    user_store: UserStore = Depends(get_user_store),
) -> RedirectResponse:
    require_admin(current_user)
    if len(password) < 12:
        raise HTTPException(status_code=400, detail="password must contain at least 12 characters")

    user_store.update_password(user_id, hash_password(password))
    logger.info("Admin changed user password admin=%s target_user_id=%s", current_user.username, user_id)
    return redirect("/web/admin")


@router.post("/web/admin/users/reset-otp", response_class=HTMLResponse)
def admin_reset_user_otp(
    request: Request,
    user_id: str = Form(...),
    current_user: StoredUser = Depends(get_web_user),
    user_store: UserStore = Depends(get_user_store),
    settings: Settings = Depends(get_settings),
) -> HTMLResponse:
    require_admin(current_user)
    otp_secret = create_otp_secret()
    updated_user = user_store.update_otp_secret(user_id, otp_secret)
    provisioning_uri = create_provisioning_uri(otp_secret, updated_user.username, settings.otp_issuer_name)
    logger.info("Admin reset OTP admin=%s target_user=%s", current_user.username, updated_user.username)

    return templates.TemplateResponse(
        request,
        "admin.html",
        {
            "user": current_user,
            "users": user_store.list_users(),
            "roles": [UserRole.USER, UserRole.ADMIN],
            "created_user": updated_user,
            "created_otp_secret": otp_secret,
            "created_otp_uri": provisioning_uri,
            "created_otp_qr": create_qr_data_uri(provisioning_uri),
            "error": None,
        },
    )
