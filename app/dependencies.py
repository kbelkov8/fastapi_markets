from fastapi import Depends, HTTPException
from app.auth import get_current_user
from app.models.users import Users


def require_user(user: Users | None = Depends(get_current_user)):
    if user is None:
        raise HTTPException(401)
    return user


def require_role(role):
    def checker(user: Users = Depends(require_user)):
        if user.role != role:
            raise HTTPException(403)
        return user
    return checker
