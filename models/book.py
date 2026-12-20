from typing import TYPE_CHECKING, Optional

from sqlalchemy import Boolean, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.base import Base
from models.genre import book_genres

if TYPE_CHECKING:
    from models.genre import Genre
    from models.reading_log import ReadingLog


class Book(Base):
    """Book registered on the user's bookshelf."""

    __tablename__ = "books"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    author: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    rating: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    review: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(
        String(20), nullable=False, default="want_to_read"
    )
    favorite: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False
    )

    genres: Mapped[list["Genre"]] = relationship(
        secondary=book_genres,
        back_populates="books",
    )

    reading_logs: Mapped[list["ReadingLog"]] = relationship(
        back_populates="book",
        cascade="all, delete-orphan",
    )
