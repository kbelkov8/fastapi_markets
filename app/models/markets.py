from sqlalchemy.orm import mapped_column, Mapped
from sqlalchemy import Integer, String

from app.database import Base


class Markets(Base):
    __tablename__ = "markets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String)
    adress: Mapped[str] = mapped_column(String, unique=True)
    operating_mode: Mapped[str] = mapped_column(String)