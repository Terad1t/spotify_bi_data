"""High-level transformation pipeline for Spotify raw payloads."""

from __future__ import annotations

from typing import Any

import pandas as pd

from app.transform.cleaning import clean_tracks_frame, coerce_numeric_columns, coerce_nullable_strings, standardize_columns
from app.transform.metrics import add_audio_metrics


def build_curated_payload(raw_payload: dict[str, Any]) -> dict[str, list[dict[str, Any]]]:
    """Convert raw Spotify JSON into curated records for loading."""
    tracks = clean_tracks_frame(raw_payload.get("tracks", []))
    tracks = add_audio_metrics(tracks)

    artists = pd.DataFrame(raw_payload.get("artists", []))
    if not artists.empty:
        artists = standardize_columns(artists).drop_duplicates(subset=[col for col in ["artist_id"] if col in artists.columns])
        artists = coerce_nullable_strings(artists)
        artists = coerce_numeric_columns(artists, ["artist_popularity", "artist_followers"], integer=True)

    albums = pd.DataFrame(raw_payload.get("albums", []))
    if not albums.empty:
        albums = standardize_columns(albums).drop_duplicates(subset=[col for col in ["album_id"] if col in albums.columns])
        albums = coerce_nullable_strings(albums)
        albums = coerce_numeric_columns(albums, ["album_total_tracks", "album_popularity"], integer=True)

    audio_features = pd.DataFrame(raw_payload.get("audio_features", []))
    if not audio_features.empty:
        audio_features = standardize_columns(audio_features).drop_duplicates(subset=[col for col in ["id"] if col in audio_features.columns])
        audio_features = coerce_nullable_strings(audio_features)
        audio_features = coerce_numeric_columns(audio_features, ["key", "mode", "time_signature"], integer=True)

    playlists = pd.DataFrame(raw_payload.get("playlists", []))
    if not playlists.empty:
        playlists = standardize_columns(playlists).drop_duplicates(subset=[col for col in ["playlist_id"] if col in playlists.columns])
        playlists = coerce_nullable_strings(playlists)

    return {
        "tracks": tracks.to_dict(orient="records"),
        "artists": artists.to_dict(orient="records") if not artists.empty else [],
        "albums": albums.to_dict(orient="records") if not albums.empty else [],
        "audio_features": audio_features.to_dict(orient="records") if not audio_features.empty else [],
        "playlists": playlists.to_dict(orient="records") if not playlists.empty else [],
    }
