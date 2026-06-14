from fastapi import FastAPI

from app.auth.routes import router as auth_router
from app.config import get_settings
from app.files.routes import router as files_router
from app.logging_config import configure_logging
from app.security_headers import SecurityHeadersMiddleware
from app.web.routes import router as web_router


settings = get_settings()
configure_logging(settings.api_log_file)
app = FastAPI(title=settings.app_name)
app.add_middleware(SecurityHeadersMiddleware)
app.include_router(auth_router)
app.include_router(files_router)
app.include_router(web_router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": settings.app_name}
