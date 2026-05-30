"""PostgreSQL engine and schema management helpers."""

from __future__ import annotations

from contextlib import contextmanager
from typing import Iterator

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

from app.config.settings import Settings


def build_engine(settings: Settings) -> Engine:
    """Create a SQLAlchemy engine using the configured database URL."""
    return create_engine(settings.database_url, pool_pre_ping=True, future=True)


@contextmanager
def engine_session(settings: Settings) -> Iterator[Engine]:
    """Yield a SQLAlchemy engine and dispose it afterwards."""
    engine = build_engine(settings)
    try:
        yield engine
    finally:
        engine.dispose()


def initialize_schemas(engine: Engine) -> None:
    """Create the staging and warehouse schemas if they do not exist."""
    statements = [
        "CREATE SCHEMA IF NOT EXISTS staging",
        "CREATE SCHEMA IF NOT EXISTS warehouse",
    ]
    with engine.begin() as connection:
        for statement in statements:
            connection.execute(text(statement))
