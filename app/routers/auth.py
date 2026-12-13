from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import get_settings
from ..database import get_db
from ..models import User
from ..schemas import LoginIn, RegisterIn, UserOut
from ..security import (
    COOKIE_NAME, create_access_token, get_current_user, hash_password, login_limiter,
    require_same_origin_header, verify_password,
)

router = APIRouter(prefix="/api/auth", tags=["auth"], dependencies=[Depends(require_same_origin_header)])
settings = get_settings()


def _set_cookie(response: Response, user_id: int) -> None:
    response.set_cookie(
        COOKIE_NAME, create_access_token(user_id), httponly=True, samesite="lax",
        secure=settings.cookie_secure, max_age=settings.access_token_minutes * 60, path="/",
    )


@router.post("/register", response_model=UserOut, status_code=201)
def register(body: RegisterIn, request: Request, response: Response, db: Session = Depends(get_db)):
    login_limiter.check(f"reg:{request.client.host if request.client else 'x'}")
    email = body.email.lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(status_code=409, detail="An account with this email already exists.")
    user = User(name=body.name.strip(), email=email, password_hash=hash_password(body.password),
                bar_enrolment_no=body.bar_enrolment_no.strip(), state_bar=body.state_bar.strip())
    db.add(user)
    db.commit()
    _set_cookie(response, user.id)
    return user


@router.post("/login", response_model=UserOut)
def login(body: LoginIn, request: Request, response: Response, db: Session = Depends(get_db)):
    login_limiter.check(f"login:{request.client.host if request.client else 'x'}:{body.email.lower()}")
    user = db.scalar(select(User).where(User.email == body.email.lower()))
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Incorrect email or password.")
    _set_cookie(response, user.id)
    return user


@router.post("/logout", status_code=204)
def logout(response: Response):
    response.delete_cookie(COOKIE_NAME, path="/")


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user
