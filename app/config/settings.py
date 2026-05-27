"""Application settings loaded from environment variables."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
import os

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True, slots=True)
class Settings:
    """Runtime configuration for the project."""

    spotify_client_id: str
    spotify_client_secret: str
    spotify_redirect_uri: str
    spotify_scope: str
    postgres_host: str
    postgres_port: int
    postgres_db: str
    postgres_user: str
    postgres_password: str
    database_url: str
    raw_data_dir: Path
    staging_data_dir: Path
    processed_data_dir: Path
    max_retries: int = 3
    retry_wait_seconds: int = 2
    page_size: int = 100
    app_env: str = "development"
    app_log_level: str = "INFO"

    @property
    def warehouse_schema(self) -> str:
        return "warehouse"

    @property
    def staging_schema(self) -> str:
        return "staging"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Load and cache settings from the environment."""
    return Settings(
        spotify_client_id=os.getenv("SPOTIFY_CLIENT_ID", ""),
        spotify_client_secret=os.getenv("SPOTIFY_CLIENT_SECRET", ""),
        spotify_redirect_uri=os.getenv("SPOTIFY_REDIRECT_URI", "http://localhost:8080/callback"),
        spotify_scope=os.getenv("SPOTIFY_SCOPE", "playlist-read-private playlist-read-collaborative user-read-recently-played"),
        postgres_host=os.getenv("POSTGRES_HOST", "postgres"),
        postgres_port=int(os.getenv("POSTGRES_PORT", "5432")),
        postgres_db=os.getenv("POSTGRES_DB", "spotify_dw"),
        postgres_user=os.getenv("POSTGRES_USER", "spotify_user"),
        postgres_password=os.getenv("POSTGRES_PASSWORD", "spotify_password"),
        database_url=os.getenv("DATABASE_URL", "postgresql+psycopg2://spotify_user:spotify_password@postgres:5432/spotify_dw"),
        raw_data_dir=Path(os.getenv("RAW_DATA_DIR", "data/raw")),
        staging_data_dir=Path(os.getenv("STAGING_DATA_DIR", "data/staging")),
        processed_data_dir=Path(os.getenv("PROCESSED_DATA_DIR", "data/processed")),
        max_retries=int(os.getenv("MAX_RETRIES", "3")),
        retry_wait_seconds=int(os.getenv("RETRY_WAIT_SECONDS", "2")),
        page_size=int(os.getenv("PAGE_SIZE", "100")),
        app_env=os.getenv("APP_ENV", "development"),
        app_log_level=os.getenv("APP_LOG_LEVEL", "INFO"),
    )
