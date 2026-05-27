with source_data as (
    select *
    from {{ source('spotify_staging', 'stg_artists') }}
)

select
    artist_id,
    nullif(artist_name, '') as artist_name,
    artist_popularity::integer as artist_popularity,
    artist_followers::bigint as artist_followers,
    genres,
    nullif(artist_external_url, '') as artist_external_url
from source_data
