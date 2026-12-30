import secrets
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.database import SessionLocal, init_db
from app.models import SystemErrorLog
from app.routers import admin, assistant, auth, cases, dashboard, pages, schemes
from app.seed import seed_database


STATIC_DIR = Path(__file__).resolve().parent.parent / "static"


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    description="JanMitra AI — Multilingual AI Government Service Assistant",
    version="1.1.0",
    lifespan=lifespan,
)

cors_list = [o.strip() for o in settings.CORS_ORIGINS.split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

STATIC_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.middleware("http")
async def guest_session_middleware(request: Request, call_next):
    sid = request.cookies.get("guest_session")
    created_sid = None
    if not sid:
        created_sid = f"guest-{secrets.token_hex(12)}"
        request.state.guest_session = created_sid
    response = await call_next(request)
    if created_sid:
        response.set_cookie(
            key="guest_session",
            value=created_sid,
            httponly=True,
            samesite="lax",
            max_age=60 * 60 * 24 * 30,
        )
    return response


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    db = SessionLocal()
    try:
        db.add(SystemErrorLog(
            endpoint=str(request.url.path),
            severity="error",
            message=str(exc)[:1000],
            resolved=False,
        ))
        db.commit()
    except Exception:
        pass
    finally:
        db.close()
    return JSONResponse(
        status_code=500,
        content={"detail": "An unexpected internal error occurred. Our team has logged the issue."},
    )


@app.get("/api/health")
def health():
    return {"status": "ok", "app": settings.APP_NAME}


app.include_router(auth.router)
app.include_router(schemes.router)
app.include_router(assistant.router)
app.include_router(assistant.compat_router)
app.include_router(cases.router)
app.include_router(dashboard.router)
app.include_router(admin.router)
app.include_router(pages.router)
