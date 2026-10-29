from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from app import __version__
from app.config import get_settings
from app.database import SessionLocal, init_db
from app.deps import LoginRequired
from app.routers import auth, files
from app.seed import ensure_data_dir, seed_if_empty
from app.storage import ensure_storage_dir


@asynccontextmanager
async def lifespan(_: FastAPI):
    settings = get_settings()
    ensure_data_dir(settings.database_url)
    ensure_storage_dir()
    init_db()
    db = SessionLocal()
    try:
        seed_if_empty(db)
    finally:
        db.close()
    yield


settings = get_settings()
app = FastAPI(
    title=settings.app_name,
    version=__version__,
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
    lifespan=lifespan,
)

app.add_middleware(
    SessionMiddleware,
    secret_key=settings.secret_key,
    session_cookie=settings.session_cookie,
    max_age=settings.session_max_age,
    same_site="lax",
    https_only=False,
)

static_dir = Path("app/static")
static_dir.mkdir(parents=True, exist_ok=True)
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

app.include_router(auth.router)
app.include_router(files.router)


@app.exception_handler(LoginRequired)
async def login_required_handler(_: Request, __: LoginRequired):
    return RedirectResponse(url="/login", status_code=303)
