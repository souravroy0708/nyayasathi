from fastapi import APIRouter, Depends, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from ..config import BASE_DIR, get_settings
from ..models import User
from ..security import get_optional_user

router = APIRouter(include_in_schema=False)
templates = Jinja2Templates(directory=str(BASE_DIR / "app" / "templates"))
settings = get_settings()


def _ctx(request: Request, user: User | None = None) -> dict:
    return {"request": request, "user": user, "app_name": settings.app_name, "demo_mode": settings.demo_mode}


@router.get("/")
def home(request: Request, user: User | None = Depends(get_optional_user)):
    if user:
        return RedirectResponse("/app", status_code=302)
    return templates.TemplateResponse(request, "landing.html", _ctx(request))


@router.get("/login")
def login_page(request: Request, user: User | None = Depends(get_optional_user)):
    if user:
        return RedirectResponse("/app", status_code=302)
    return templates.TemplateResponse(request, "auth.html", {**_ctx(request), "mode": "login"})


@router.get("/register")
def register_page(request: Request, user: User | None = Depends(get_optional_user)):
    if user:
        return RedirectResponse("/app", status_code=302)
    return templates.TemplateResponse(request, "auth.html", {**_ctx(request), "mode": "register"})


@router.get("/app")
def workspace(request: Request, user: User | None = Depends(get_optional_user)):
    if not user:
        return RedirectResponse("/login", status_code=302)
    return templates.TemplateResponse(request, "app.html", _ctx(request, user))
