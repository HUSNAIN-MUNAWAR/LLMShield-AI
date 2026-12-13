from __future__ import annotations

from collections.abc import Generator

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import settings

connect_args = {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}
engine = create_engine(settings.database_url, connect_args=connect_args, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


class Base(DeclarativeBase):
    """Typed SQLAlchemy declarative base shared by all models."""


def init_db() -> None:
    from app import models  # noqa: F401

    Base.metadata.create_all(bind=engine)
    _ensure_legacy_sqlite_columns()


def _ensure_legacy_sqlite_columns() -> None:
    """Apply safe additive compatibility changes to an older local SQLite file.

    Production deployments should run Alembic migrations. Local development and
    the standalone test runner historically called ``create_all`` against a
    persisted SQLite file, which does not alter existing tables. Keep that
    path usable when a checkout predates the owner-scoping migration.
    """
    if engine.dialect.name != "sqlite":
        return

    additions = ("targets", "scans")
    with engine.begin() as connection:
        inspector = inspect(connection)
        for table in additions:
            columns = {column["name"] for column in inspector.get_columns(table)}
            if "owner_user_id" not in columns:
                connection.execute(text(f"ALTER TABLE {table} ADD COLUMN owner_user_id VARCHAR"))
            connection.execute(
                text(
                    f"CREATE INDEX IF NOT EXISTS ix_{table}_owner_user_id "
                    f"ON {table} (owner_user_id)"
                )
            )


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
