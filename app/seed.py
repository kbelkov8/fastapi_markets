from sqlalchemy import select, func

from app.auth import hash_password
from app.database import Base, engine, Sessionlocal
from app.models.markets import Markets
from app.models.users import Users


DEFAULT_MARKETS = [
    ("MAGNIT", "akademika parina, 22", "10:00-20:00"),
    ("fixprice", "baumana, 12", "10:00-18:00")
]

USERS = [
    ("admin", "admin", "admin"),
    ("user", "123456", "user"),
    ("user2", "1234567", "user"),
    ("user3", "12345678", "user"),
]


def init_db():
    Base.metadata.create_all(engine)

    with Sessionlocal() as db:
        if db.scalar(select(func.count()).select_from(Markets)) == 0:
            for name, adress, operating_mode in DEFAULT_MARKETS:
                db.add(Markets(name=name, adress=adress, operating_mode=operating_mode))

        if db.scalar(select(func.count()).select_from(Users)) == 0:
            for username, password, role in USERS:
                db.add(Users(username=username, password=hash_password(password), role=role))

        db.commit()
