"""Spotify API extraction logic using Spotipy."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

import pandas as pd
import spotipy
from spotipy.oauth2 import SpotifyOAuth

from app.config.settings import Settings
from app.utils.io import load_json, save_csv, save_json
from app.utils.retry import api_retry


@dataclass(slots=True)
class SpotifyEntityBundle:
    """Container for extracted Spotify entities."""

    playlists: list[dict[str, Any]]
    tracks: list[dict[str, Any]]
    artists: list[dict[str, Any]]
    albums: list[dict[str, Any]]
    audio_features: list[dict[str, Any]]
    extracted_at: str


class SpotifyExtractor:
    """Extract Spotify data with pagination, retries and raw persistence."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.client = self._build_client()

    def _build_client(self) -> spotipy.Spotify:
        """Build an authenticated Spotify client."""
        auth_manager = SpotifyOAuth(
            client_id=self.settings.spotify_client_id,
            client_secret=self.settings.spotify_client_secret,
            redirect_uri=self.settings.spotify_redirect_uri,
            scope=self.settings.spotify_scope,
            open_browser=False,
            cache_path=".spotify_cache",
        )
        return spotipy.Spotify(auth_manager=auth_manager)

    @api_retry(max_attempts=3, wait_seconds=2)
    def _request(self, method_name: str, *args: Any, **kwargs: Any) -> Any:
        """Execute a Spotify request with retry support."""
        method = getattr(self.client, method_name)
        return method(*args, **kwargs)

    def _paginate(self, initial_page: dict[str, Any]) -> Iterable[dict[str, Any]]:
        """Yield all items from a Spotify paginated response."""
        page = initial_page
        while page:
            yield from page.get("items", [])
            next_url = page.get("next")
            if not next_url:
                break
            page = self._request("next", page)

    def _chunk(self, values: list[str], size: int) -> Iterable[list[str]]:
        """Split a list into fixed-size chunks."""
        for index in range(0, len(values), size):
            yield values[index : index + size]

    def collect_playlists(self) -> list[dict[str, Any]]:
        """Collect the authenticated user's playlists."""
        playlists: list[dict[str, Any]] = []
        page = self._request("current_user_playlists", limit=self.settings.page_size)
        for item in self._paginate(page):
            playlists.append(
                {
                    "playlist_id": item["id"],
                    "playlist_name": item.get("name"),
                    "owner_id": (item.get("owner") or {}).get("id"),
                    "description": item.get("description"),
                    "followers_total": (item.get("followers") or {}).get("total"),
                    "public": item.get("public"),
                    "snapshot_id": item.get("snapshot_id"),
                }
            )
        return playlists

    def collect_tracks_from_playlists(self, playlists: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Collect tracks and nested metadata from playlist contents."""
        tracks: list[dict[str, Any]] = []
        for playlist in playlists:
            playlist_id = playlist["playlist_id"]
            page = self._request("playlist_items", playlist_id, limit=self.settings.page_size)
            for item in self._paginate(page):
                track = item.get("track") or {}
                artists = track.get("artists") or []
                album = track.get("album") or {}
                tracks.append(
                    {
                        "playlist_id": playlist_id,
                        "track_id": track.get("id"),
                        "track_name": track.get("name"),
                        "track_popularity": track.get("popularity"),
                        "track_duration_ms": track.get("duration_ms"),
                        "track_explicit": track.get("explicit"),
                        "track_preview_url": track.get("preview_url"),
                        "track_external_url": (track.get("external_urls") or {}).get("spotify"),
                        "album_id": album.get("id"),
                        "album_name": album.get("name"),
                        "album_release_date": album.get("release_date"),
                        "album_total_tracks": album.get("total_tracks"),
                        "artist_ids": [artist.get("id") for artist in artists if artist.get("id")],
                        "artist_names": [artist.get("name") for artist in artists if artist.get("name")],
                        "added_at": item.get("added_at"),
                    }
                )
        return tracks

    def collect_artists(self, tracks: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Collect unique artist details for the extracted tracks."""
        artist_ids = sorted({artist_id for row in tracks for artist_id in row.get("artist_ids", [])})
        artists: list[dict[str, Any]] = []
        for chunk in self._chunk(artist_ids, self.settings.page_size):
            if not chunk:
                continue
            response = self._request("artists", chunk)
            for item in response.get("artists", []):
                if not item:
                    continue
                artists.append(
                    {
                        "artist_id": item.get("id"),
                        "artist_name": item.get("name"),
                        "artist_popularity": item.get("popularity"),
                        "artist_followers": (item.get("followers") or {}).get("total"),
                        "genres": item.get("genres") or [],
                        "artist_external_url": (item.get("external_urls") or {}).get("spotify"),
                    }
                )
        return artists

    def collect_albums(self, tracks: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Collect unique album details for the extracted tracks."""
        album_ids = sorted({row["album_id"] for row in tracks if row.get("album_id")})
        albums: list[dict[str, Any]] = []
        for chunk in self._chunk(album_ids, self.settings.page_size):
            if not chunk:
                continue
            response = self._request("albums", chunk)
            for item in response.get("albums", []):
                if not item:
                    continue
                albums.append(
                    {
                        "album_id": item.get("id"),
                        "album_name": item.get("name"),
                        "album_type": item.get("album_type"),
                        "album_release_date": item.get("release_date"),
                        "album_total_tracks": item.get("total_tracks"),
                        "album_label": item.get("label"),
                        "album_popularity": item.get("popularity"),
                        "album_external_url": (item.get("external_urls") or {}).get("spotify"),
                    }
                )
        return albums

    def collect_audio_features(self, tracks: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Collect audio features in chunks of up to 100 tracks."""
        track_ids = [row["track_id"] for row in tracks if row.get("track_id")]
        audio_features: list[dict[str, Any]] = []
        for chunk in self._chunk(track_ids, self.settings.page_size):
            response = self._request("audio_features", chunk)
            for item in response.get("audio_features", []):
                if not item:
                    continue
                audio_features.append(item)
        return audio_features

    def extract_bundle(self) -> SpotifyEntityBundle:
        """Extract all supported Spotify entities into a single bundle."""
        playlists = self.collect_playlists()
        tracks = self.collect_tracks_from_playlists(playlists)
        artists = self.collect_artists(tracks)
        albums = self.collect_albums(tracks)
        audio_features = self.collect_audio_features(tracks)
        extracted_at = datetime.now(timezone.utc).isoformat()
        return SpotifyEntityBundle(
            playlists=playlists,
            tracks=tracks,
            artists=artists,
            albums=albums,
            audio_features=audio_features,
            extracted_at=extracted_at,
        )

    def extract_to_raw(self) -> Path:
        """Persist the extracted bundle to raw JSON and CSV files."""
        bundle = self.extract_bundle()
        raw_dir = self.settings.raw_data_dir
        raw_dir.mkdir(parents=True, exist_ok=True)
        payload = asdict(bundle)
        json_path = raw_dir / f"spotify_raw_{bundle.extracted_at.replace(':', '-')}.json"
        save_json(payload, json_path)

        for entity_name in ("playlists", "tracks", "artists", "albums", "audio_features"):
            rows = payload[entity_name]
            if rows:
                save_csv(
                    frame=pd.DataFrame(rows),
                    path=raw_dir / f"spotify_{entity_name}_{bundle.extracted_at.replace(':', '-')}.csv",
                )
        return json_path

    def load_latest_raw_payload(self) -> dict[str, Any]:
        """Load the most recent raw JSON payload from disk."""
        candidates = sorted(self.settings.raw_data_dir.glob("spotify_raw_*.json"), reverse=True)
        if not candidates:
            raise FileNotFoundError("No raw Spotify payload was found in the raw data directory.")
        return load_json(candidates[0])

    def save_processed_payload(self, payload: dict[str, list[dict[str, Any]]]) -> Path:
        """Persist a curated payload to the processed folder."""
        timestamp = datetime.now(timezone.utc).isoformat().replace(":", "-")
        processed_dir = self.settings.processed_data_dir
        processed_dir.mkdir(parents=True, exist_ok=True)
        json_path = processed_dir / f"spotify_processed_{timestamp}.json"
        save_json(payload, json_path)
        for entity_name, rows in payload.items():
            if rows:
                save_csv(
                    frame=pd.DataFrame(rows),
                    path=processed_dir / f"spotify_{entity_name}_{timestamp}.csv",
                )
        return json_path
