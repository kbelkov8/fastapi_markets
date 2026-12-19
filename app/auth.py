import hashlib
import secrets

from fastapi import Depends, Request, Response
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.sessions import Sessions
from app.models.users import Users


def hash_password(password: str):
    return hashlib.sha256(password.encode()).hexdigest()

def check_password(db: Session, username, password):
    user = db.scalar(select(Users).where(Users.username == username).select_from(Users))

    if user is None:
        return None
    if user.password != hash_password(password):
        return None
    return user

def login_user(db: Session, response: Response, user: Users):
    token = secrets.token_hex(16)
    db.add(Sessions(session_id=token, user_id=user.id))
    db.commit()
    response.set_cookie("session_id", token)

def logout_user(db: Session, response: Response, request: Request):
    token = request.cookies.get("session_id")
    db.execute(delete(Sessions).where(Sessions.session_id == token))
    db.commit()
    response.delete_cookie("session_id")

def get_current_user(request: Request, db: Session = Depends(get_db)):
    token = request.cookies.get("session_id")
    if not token:
        return None
    session = db.scalar(select(Sessions).where(Sessions.session_id == token))
    return session.user if session else None
