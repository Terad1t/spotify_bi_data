"""Load curated Spotify data into PostgreSQL staging and warehouse schemas."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any

import pandas as pd
from sqlalchemy import text

from app.config.settings import Settings
from app.database.postgres import build_engine, initialize_schemas
from app.transform.cleaning import coerce_numeric_columns
from app.utils.io import load_json


@dataclass(slots=True)
class DataWarehouseLoader:
    """Load processed Spotify datasets into PostgreSQL."""

    settings: Settings

    def _prepare_frame(self, frame: pd.DataFrame) -> pd.DataFrame:
        """Convert nested objects to text so PostgreSQL can persist them safely."""
        prepared = frame.copy()
        for column in prepared.columns:
            if prepared[column].dtype == "object":
                prepared[column] = prepared[column].apply(
                    lambda value: json.dumps(value, ensure_ascii=False) if isinstance(value, (list, dict)) else value
                )
        return prepared

    def _load_processed_payload(self) -> dict[str, list[dict[str, Any]]]:
        candidates = sorted(self.settings.processed_data_dir.glob("spotify_processed_*.json"), reverse=True)
        if not candidates:
            raise FileNotFoundError("No processed Spotify payload was found in the processed data directory.")
        return load_json(candidates[0])

    def _write_frame(self, frame: pd.DataFrame, schema: str, table_name: str) -> None:
        engine = build_engine(self.settings)
        try:
            initialize_schemas(engine)
            with engine.begin() as connection:
                connection.execute(text(f"DELETE FROM {schema}.{table_name}"))
                if not frame.empty:
                    self._prepare_frame(frame).to_sql(
                        table_name,
                        con=connection,
                        schema=schema,
                        if_exists="append",
                        index=False,
                    )
        finally:
            engine.dispose()

    def _replace_dimension(self, frame: pd.DataFrame, schema: str, table_name: str) -> None:
        if frame.empty:
            return
        engine = build_engine(self.settings)
        try:
            initialize_schemas(engine)
            with engine.begin() as connection:
                connection.execute(text(f"DELETE FROM {schema}.{table_name}"))
                self._prepare_frame(frame).to_sql(table_name, con=connection, schema=schema, if_exists="append", index=False)
        finally:
            engine.dispose()

    def load_from_processed(self) -> None:
        """Load processed payload into staging and warehouse tables."""
        payload = self._load_processed_payload()
        tracks = pd.DataFrame(payload.get("tracks", []))
        artists = pd.DataFrame(payload.get("artists", []))
        albums = pd.DataFrame(payload.get("albums", []))
        audio_features = pd.DataFrame(payload.get("audio_features", []))

        tracks = coerce_numeric_columns(tracks, ["track_popularity", "track_duration_ms", "album_total_tracks", "release_year"], integer=True)
        artists = coerce_numeric_columns(artists, ["artist_popularity", "artist_followers"], integer=True)
        albums = coerce_numeric_columns(albums, ["album_total_tracks", "album_popularity"], integer=True)
        audio_features = coerce_numeric_columns(audio_features, ["key", "mode", "time_signature"], integer=True)

        staging_track_columns = [
            "playlist_id",
            "track_id",
            "track_name",
            "track_popularity",
            "track_duration_ms",
            "track_explicit",
            "track_preview_url",
            "track_external_url",
            "album_id",
            "album_name",
            "album_release_date",
            "album_total_tracks",
            "artist_ids",
            "artist_names",
            "added_at",
        ]
        staging_tracks = tracks[[column for column in staging_track_columns if column in tracks.columns]].copy()

        self._write_frame(staging_tracks, "staging", "stg_tracks")
        self._write_frame(artists, "staging", "stg_artists")
        self._write_frame(albums, "staging", "stg_albums")
        self._write_frame(audio_features, "staging", "stg_audio_features")

        if not tracks.empty:
            dim_tracks_columns = [
                "track_id",
                "playlist_id",
                "track_name",
                "track_popularity",
                "track_duration_ms",
                "track_explicit",
                "track_preview_url",
                "track_external_url",
                "album_id",
                "album_name",
                "album_release_date",
                "album_total_tracks",
                "artist_ids",
                "artist_names",
                "added_at",
            ]
            dim_tracks = tracks[[column for column in dim_tracks_columns if column in tracks.columns]].drop_duplicates(subset=[col for col in ["track_id"] if col in tracks.columns]).copy()
            if "artist_names" in dim_tracks.columns:
                dim_tracks["primary_artist_name"] = dim_tracks["artist_names"].apply(lambda value: value[0] if isinstance(value, list) and value else None)
            self._replace_dimension(dim_tracks, "warehouse", "dim_tracks")

            dim_albums = tracks[[column for column in tracks.columns if column.startswith("album_") or column in {"album_id"}]].drop_duplicates(subset=["album_id"]) if "album_id" in tracks.columns else pd.DataFrame()
            if not dim_albums.empty:
                self._replace_dimension(dim_albums, "warehouse", "dim_albums")

            dim_artists = artists.drop_duplicates(subset=[col for col in ["artist_id"] if col in artists.columns]).copy()
            self._replace_dimension(dim_artists, "warehouse", "dim_artists")

            fact = tracks.merge(audio_features, how="left", left_on="track_id", right_on="id", suffixes=("", "_audio")) if not audio_features.empty else tracks.copy()
            if "id" in fact.columns:
                fact = fact.drop(columns=["id"])
            self._replace_dimension(fact, "warehouse", "fact_track_metrics")

            if "added_at" in tracks.columns:
                dim_time = pd.DataFrame({"date_day": pd.to_datetime(tracks["added_at"], errors="coerce", utc=True).dt.floor("D")}).dropna().drop_duplicates()
                dim_time["date_key"] = dim_time["date_day"].dt.strftime("%Y%m%d")
                dim_time["date_value"] = dim_time["date_day"].dt.date
                self._replace_dimension(dim_time, "warehouse", "dim_time")
