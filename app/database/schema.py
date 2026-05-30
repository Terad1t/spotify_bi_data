"""Database schema helpers for the Spotify warehouse."""

from __future__ import annotations

from sqlalchemy import text
from sqlalchemy.engine import Engine


DDL_STATEMENTS = [
    """
    CREATE TABLE IF NOT EXISTS staging.stg_tracks (
        playlist_id TEXT,
        track_id TEXT,
        track_name TEXT,
        track_popularity INTEGER,
        track_duration_ms BIGINT,
        track_explicit BOOLEAN,
        track_preview_url TEXT,
        track_external_url TEXT,
        album_id TEXT,
        album_name TEXT,
        album_release_date TEXT,
        album_total_tracks INTEGER,
        artist_ids TEXT,
        artist_names TEXT,
        added_at TIMESTAMPTZ
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS warehouse.dim_artists (
        artist_id TEXT PRIMARY KEY,
        artist_name TEXT,
        artist_popularity INTEGER,
        artist_followers BIGINT,
        genres TEXT,
        artist_external_url TEXT
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS warehouse.dim_tracks (
        track_id TEXT PRIMARY KEY,
        playlist_id TEXT,
        track_name TEXT,
        track_popularity INTEGER,
        track_duration_ms BIGINT,
        track_explicit BOOLEAN,
        track_preview_url TEXT,
        track_external_url TEXT,
        album_id TEXT,
        album_name TEXT,
        album_release_date TEXT,
        album_total_tracks INTEGER,
        artist_ids TEXT,
        artist_names TEXT,
        added_at TIMESTAMPTZ,
        primary_artist_name TEXT
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS warehouse.dim_albums (
        album_id TEXT PRIMARY KEY,
        album_name TEXT,
        album_type TEXT,
        album_release_date TEXT,
        album_total_tracks INTEGER,
        album_label TEXT,
        album_popularity INTEGER,
        album_external_url TEXT
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS warehouse.dim_time (
        date_key TEXT PRIMARY KEY,
        date_day DATE,
        date_value DATE
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS warehouse.fact_track_metrics (
        playlist_id TEXT,
        track_id TEXT,
        track_name TEXT,
        track_popularity INTEGER,
        track_duration_ms BIGINT,
        track_explicit BOOLEAN,
        track_preview_url TEXT,
        track_external_url TEXT,
        album_id TEXT,
        album_name TEXT,
        album_release_date TEXT,
        album_total_tracks INTEGER,
        artist_ids TEXT,
        artist_names TEXT,
        added_at TIMESTAMPTZ,
        danceability DOUBLE PRECISION,
        energy DOUBLE PRECISION,
        key INTEGER,
        loudness DOUBLE PRECISION,
        mode INTEGER,
        speechiness DOUBLE PRECISION,
        acousticness DOUBLE PRECISION,
        instrumentalness DOUBLE PRECISION,
        liveness DOUBLE PRECISION,
        valence DOUBLE PRECISION,
        tempo DOUBLE PRECISION,
        duration_ms DOUBLE PRECISION,
        time_signature INTEGER,
        audio_intensity DOUBLE PRECISION,
        tempo_bucket TEXT,
        track_duration_min DOUBLE PRECISION,
        release_year INTEGER,
        popularity_band TEXT
    )
    """,
]


def create_warehouse_tables(engine: Engine) -> None:
    """Create the target warehouse tables."""
    with engine.begin() as connection:
        connection.execute(text("CREATE SCHEMA IF NOT EXISTS staging"))
        connection.execute(text("CREATE SCHEMA IF NOT EXISTS warehouse"))
        for statement in DDL_STATEMENTS:
            connection.execute(text(statement))
