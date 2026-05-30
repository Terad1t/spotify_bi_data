"""Data cleaning helpers for Spotify datasets."""

from __future__ import annotations

from typing import Any

import pandas as pd


STRING_COLUMNS = [
    "track_name",
    "album_name",
    "playlist_name",
    "artist_name",
]


def standardize_columns(frame: pd.DataFrame) -> pd.DataFrame:
    """Normalize dataframe column names to snake_case."""
    renamed = frame.copy()
    renamed.columns = (
        renamed.columns.str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
        .str.replace("-", "_", regex=False)
    )
    return renamed


def coerce_nullable_strings(frame: pd.DataFrame) -> pd.DataFrame:
    """Replace nulls in text columns with empty strings."""
    cleaned = frame.copy()
    for column in cleaned.columns:
        if cleaned[column].dtype == "object":
            cleaned[column] = cleaned[column].fillna("")
    return cleaned


def coerce_numeric_columns(frame: pd.DataFrame, columns: list[str], *, integer: bool = False) -> pd.DataFrame:
    """Coerce selected columns to numeric types, preserving missing values."""
    cleaned = frame.copy()
    for column in columns:
        if column in cleaned.columns:
            cleaned[column] = pd.to_numeric(cleaned[column], errors="coerce")
            if integer:
                cleaned[column] = cleaned[column].astype("Int64")
    return cleaned


def parse_datetime_columns(frame: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    """Convert selected columns to datetime, tolerating bad values."""
    parsed = frame.copy()
    for column in columns:
        if column in parsed.columns:
            parsed[column] = pd.to_datetime(parsed[column], errors="coerce", utc=True)
    return parsed


def explode_artist_ids(frame: pd.DataFrame) -> pd.DataFrame:
    """Explode the artist_id list into a normalized track-artist bridge."""
    if "artist_ids" not in frame.columns:
        return pd.DataFrame(columns=["track_id", "artist_id"])
    exploded = frame[["track_id", "artist_ids"]].explode("artist_ids")
    exploded = exploded.rename(columns={"artist_ids": "artist_id"})
    return exploded.dropna(subset=["track_id", "artist_id"]).drop_duplicates()


def clean_tracks_frame(records: list[dict[str, Any]]) -> pd.DataFrame:
    """Return a cleaned dataframe for track-level analysis."""
    frame = pd.DataFrame(records)
    if frame.empty:
        return frame
    frame = standardize_columns(frame)
    frame = coerce_nullable_strings(frame)
    frame = coerce_numeric_columns(frame, ["track_popularity", "track_duration_ms", "album_total_tracks"], integer=True)
    frame = parse_datetime_columns(frame, ["added_at", "album_release_date"])
    frame = frame.drop_duplicates(subset=[column for column in ["track_id", "playlist_id"] if column in frame.columns])
    return frame
