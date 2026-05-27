with artists as (
    select *
    from {{ ref('stg_spotify__artists') }}
)

select
    artist_id,
    artist_name,
    artist_popularity,
    artist_followers,
    genres,
    artist_external_url
from artists
