"""High-level database loading utilities."""

from __future__ import annotations

from app.config.settings import Settings
from app.database.postgres import build_engine
from app.database.schema import create_warehouse_tables


def bootstrap_database(settings: Settings) -> None:
    """Create schemas and tables needed by the project."""
    engine = build_engine(settings)
    try:
        create_warehouse_tables(engine)
    finally:
        engine.dispose()
