from collections.abc import Generator

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

DATABASE_URL = "sqlite:///./na_estante.db"

DEFAULT_GENRES: list[str] = [
    "Ficção",
    "Fantasia",
    "Ficção Científica",
    "Romance",
    "Suspense",
    "Terror",
    "Biografia",
    "História",
    "Autoajuda",
    "Não-ficção",
    "Poesia",
    "Clássicos",
    "Técnico",
]

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)


@event.listens_for(Engine, "connect")
def set_sqlite_pragma(dbapi_connection, _connection_record) -> None:
    # SQLite disables foreign key enforcement by default.
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    """Yield a scoped database session per request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def seed_genres() -> None:
    """Insert missing default genres idempotently."""
    from models.genre import Genre

    db = SessionLocal()
    try:
        existing_names = {name for (name,) in db.query(Genre.name).all()}
        missing = [
            Genre(name=name) for name in DEFAULT_GENRES if name not in existing_names
        ]
        if missing:
            db.add_all(missing)
            db.commit()
    finally:
        db.close()


def init_db() -> None:
    """Create database tables and seed default genres."""
    import models  # noqa: F401
    from models.base import Base

    Base.metadata.create_all(bind=engine)
    seed_genres()
