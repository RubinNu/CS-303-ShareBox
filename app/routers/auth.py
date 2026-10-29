from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import User
from app.security import hash_password, verify_password

router = APIRouter(tags=["auth"])
templates = Jinja2Templates(directory="app/templates")


def _redirect_home() -> RedirectResponse:
    return RedirectResponse(url="/", status_code=303)


@router.get("/register", response_class=HTMLResponse)
async def register_form(request: Request, user: User | None = Depends(get_current_user)):
    if user:
        return _redirect_home()
    return templates.TemplateResponse(
        request,
        "register.html",
        {"title": "Create account", "error": None},
    )


@router.post("/register")
async def register(
    request: Request,
    username: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db),
    user: User | None = Depends(get_current_user),
):
    if user:
        return _redirect_home()

    username = username.strip()
    email = email.strip().lower()
    error = None

    if len(username) < 3 or len(username) > 64:
        error = "Username must be between 3 and 64 characters."
    elif len(password) < 8:
        error = "Password must be at least 8 characters."
    elif db.scalar(select(User).where(User.username == username)):
        error = "That username is already taken."
    elif db.scalar(select(User).where(User.email == email)):
        error = "That email is already registered."

    if error:
        return templates.TemplateResponse(
            request,
            "register.html",
            {"title": "Create account", "error": error},
            status_code=400,
        )

    new_user = User(
        username=username,
        email=email,
        password_hash=hash_password(password),
        role="user",
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    request.session["user_id"] = new_user.id
    return _redirect_home()


@router.get("/login", response_class=HTMLResponse)
async def login_form(request: Request, user: User | None = Depends(get_current_user)):
    if user:
        return _redirect_home()
    return templates.TemplateResponse(
        request,
        "login.html",
        {"title": "Sign in", "error": None},
    )


@router.post("/login")
async def login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db),
    user: User | None = Depends(get_current_user),
):
    if user:
        return _redirect_home()

    username = username.strip()
    account = db.scalar(select(User).where(User.username == username))
    if account is None or not verify_password(password, account.password_hash):
        return templates.TemplateResponse(
            request,
            "login.html",
            {"title": "Sign in", "error": "Invalid username or password."},
            status_code=401,
        )

    request.session["user_id"] = account.id
    return _redirect_home()


@router.post("/logout")
async def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="/login", status_code=303)
