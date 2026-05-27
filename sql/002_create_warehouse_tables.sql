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
);

CREATE TABLE IF NOT EXISTS staging.stg_artists (
    artist_id TEXT,
    artist_name TEXT,
    artist_popularity INTEGER,
    artist_followers BIGINT,
    genres TEXT,
    artist_external_url TEXT
);

CREATE TABLE IF NOT EXISTS staging.stg_albums (
    album_id TEXT,
    album_name TEXT,
    album_type TEXT,
    album_release_date TEXT,
    album_total_tracks INTEGER,
    album_label TEXT,
    album_popularity INTEGER,
    album_external_url TEXT
);

CREATE TABLE IF NOT EXISTS staging.stg_audio_features (
    id TEXT,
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
    time_signature INTEGER
);
