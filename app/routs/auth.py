from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth import get_current_user, check_password, hash_password, login_user, logout_user
from app.database import get_db
from app.models.users import Users
from app.templates import templates


router = APIRouter()


def account_page(request, register=False, error=None):
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={"register": register, "error": error},
        status_code=400 if error else 200
    )

@router.get("/")
def home(request: Request, user: Users | None = Depends(get_current_user)):
    if user:
        return RedirectResponse("/markets", status_code=303)
    return account_page(request)

@router.get("/register")
def register_page(request: Request):
    return account_page(request, register=True)

@router.post("/register")
def register(
        request: Request,
        username: str = Form(),
        password: str = Form(),
        db: Session = Depends(get_db)
):
    user = Users(username=username, password=hash_password(password), role="user")
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        return account_page(request, True, "Этот логин уже занят.")
    response = RedirectResponse("/markets", status_code=303)
    login_user(db, response, user)
    return response

@router.post("/api/login")
def login(
        request: Request,
        username: str = Form(),
        password: str = Form(),
        db: Session = Depends(get_db)
):
    user = check_password(db, username.strip(), password)
    if user is None:
        return account_page(request, error="Неверный логин или пароль.")
    response = RedirectResponse("/markets", status_code=303)
    login_user(db, response, user)
    return response

@router.post("/api/logout")
def logout(request: Request, db: Session = Depends(get_db)):
    response = RedirectResponse("/", status_code=303)
    logout_user(db, response, request)
    return response
