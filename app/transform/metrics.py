"""Derived metrics for Spotify audio and popularity analysis."""

from __future__ import annotations

import pandas as pd


def add_audio_metrics(frame: pd.DataFrame) -> pd.DataFrame:
    """Add analytical metrics used by the BI layer."""
    enriched = frame.copy()
    if enriched.empty:
        return enriched

    if {"energy", "danceability"}.issubset(enriched.columns):
        enriched["audio_intensity"] = (enriched["energy"].fillna(0) + enriched["danceability"].fillna(0)) / 2
    if "tempo" in enriched.columns:
        enriched["tempo_bucket"] = pd.cut(
            enriched["tempo"].fillna(0),
            bins=[0, 90, 120, 150, 300],
            labels=["slow", "moderate", "fast", "very_fast"],
            include_lowest=True,
        )
    if "track_duration_ms" in enriched.columns:
        enriched["track_duration_min"] = enriched["track_duration_ms"].fillna(0) / 60000
    if "album_release_date" in enriched.columns:
        enriched["release_year"] = pd.to_datetime(enriched["album_release_date"], errors="coerce", utc=True).dt.year
    if "track_popularity" in enriched.columns:
        enriched["popularity_band"] = pd.cut(
            enriched["track_popularity"].fillna(0),
            bins=[-1, 25, 50, 75, 100],
            labels=["low", "medium", "high", "top"],
        )
    return enriched
