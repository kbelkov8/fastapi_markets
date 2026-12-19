from fastapi import Request
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.auth import check_password
from app.database import Base
from app.routs.auth import register


def test_registration():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    with Session(engine) as db:
        request = Request({"type": "http"})
        register(request, "ivan", "test1234", db)
        user = check_password(db, "ivan", "test1234")

        assert user is not None
        assert user.role == "user"
