with tracks as (
    select *
    from {{ ref('stg_spotify__tracks') }}
),
audio_features as (
    select *
    from {{ ref('stg_spotify__audio_features') }}
)

select
    t.track_id,
    t.playlist_id,
    t.track_name,
    t.track_popularity,
    t.track_duration_ms,
    t.track_explicit,
    t.track_preview_url,
    t.track_external_url,
    t.album_id,
    t.album_name,
    t.album_release_date,
    t.album_total_tracks,
    t.artist_ids,
    t.artist_names,
    t.added_at,
    a.danceability,
    a.energy,
    a.key,
    a.loudness,
    a.mode,
    a.speechiness,
    a.acousticness,
    a.instrumentalness,
    a.liveness,
    a.valence,
    a.tempo,
    a.duration_ms,
    a.time_signature
from tracks t
left join audio_features a
    on t.track_id = a.track_id
