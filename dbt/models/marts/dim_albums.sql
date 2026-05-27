with albums as (
    select *
    from {{ ref('stg_spotify__albums') }}
)

select
    album_id,
    album_name,
    album_type,
    album_release_date,
    album_total_tracks,
    album_label,
    album_popularity,
    album_external_url
from albums
