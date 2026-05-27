with source_data as (
    select *
    from {{ source('spotify_staging', 'stg_albums') }}
)

select
    album_id,
    nullif(album_name, '') as album_name,
    nullif(album_type, '') as album_type,
    album_release_date,
    album_total_tracks::integer as album_total_tracks,
    nullif(album_label, '') as album_label,
    album_popularity::integer as album_popularity,
    nullif(album_external_url, '') as album_external_url
from source_data
