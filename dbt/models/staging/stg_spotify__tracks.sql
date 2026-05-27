with source_data as (
    select *
    from {{ source('spotify_staging', 'stg_tracks') }}
),

cleaned as (
    select
        playlist_id,
        track_id,
        nullif(track_name, '') as track_name,
        track_popularity::integer as track_popularity,
        track_duration_ms::bigint as track_duration_ms,
        track_explicit::boolean as track_explicit,
        nullif(track_preview_url, '') as track_preview_url,
        nullif(track_external_url, '') as track_external_url,
        album_id,
        nullif(album_name, '') as album_name,
        album_release_date,
        album_total_tracks::integer as album_total_tracks,
        artist_ids,
        artist_names,
        added_at
    from source_data
)

select *
from cleaned
