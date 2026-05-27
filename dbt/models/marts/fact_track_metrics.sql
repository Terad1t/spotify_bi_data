with tracks as (
    select *
    from {{ ref('stg_spotify__tracks') }}
),
audio_features as (
    select *
    from {{ ref('stg_spotify__audio_features') }}
)

select
    t.playlist_id,
    t.track_id,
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
    a.time_signature,
    ((coalesce(a.energy, 0) + coalesce(a.danceability, 0)) / 2.0) as audio_intensity,
    case
        when a.tempo < 90 then 'slow'
        when a.tempo < 120 then 'moderate'
        when a.tempo < 150 then 'fast'
        else 'very_fast'
    end as tempo_bucket,
    t.track_duration_ms / 60000.0 as track_duration_min,
    extract(year from t.added_at)::integer as release_year,
    case
        when t.track_popularity >= 75 then 'top'
        when t.track_popularity >= 50 then 'high'
        when t.track_popularity >= 25 then 'medium'
        else 'low'
    end as popularity_band
from tracks t
left join audio_features a
    on t.track_id = a.track_id
