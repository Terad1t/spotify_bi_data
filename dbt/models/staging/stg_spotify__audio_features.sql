with source_data as (
    select *
    from {{ source('spotify_staging', 'stg_audio_features') }}
)

select
    id as track_id,
    danceability::double precision as danceability,
    energy::double precision as energy,
    key::integer as key,
    loudness::double precision as loudness,
    mode::integer as mode,
    speechiness::double precision as speechiness,
    acousticness::double precision as acousticness,
    instrumentalness::double precision as instrumentalness,
    liveness::double precision as liveness,
    valence::double precision as valence,
    tempo::double precision as tempo,
    duration_ms::double precision as duration_ms,
    time_signature::integer as time_signature
from source_data
