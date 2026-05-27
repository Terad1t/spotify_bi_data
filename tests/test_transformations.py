from app.transform.cleaning import clean_tracks_frame
from app.transform.metrics import add_audio_metrics


def test_clean_tracks_frame_normalizes_and_deduplicates():
    records = [
        {"Track Name": "Song A", "Track ID": "1", "Added At": "2026-01-01T00:00:00Z"},
        {"Track Name": "Song A", "Track ID": "1", "Added At": "2026-01-01T00:00:00Z"},
    ]

    frame = clean_tracks_frame(records)

    assert list(frame.columns) == ["track_name", "track_id", "added_at"]
    assert len(frame) == 1


def test_add_audio_metrics_creates_derived_columns():
    frame = clean_tracks_frame([
        {
            "Track Name": "Song A",
            "Track ID": "1",
            "Added At": "2026-01-01T00:00:00Z",
            "energy": 0.8,
            "danceability": 0.6,
            "tempo": 128,
            "track_duration_ms": 180000,
            "track_popularity": 80,
        }
    ])

    enriched = add_audio_metrics(frame)

    assert "audio_intensity" in enriched.columns
    assert "tempo_bucket" in enriched.columns
    assert "track_duration_min" in enriched.columns
    assert "popularity_band" in enriched.columns
