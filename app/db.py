from __future__ import annotations

from sqlmodel import SQLModel, create_engine, Session
from app.config import settings

engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)


def create_db_and_tables() -> None:
    # In production you rely on Alembic migrations.
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session
