{% snapshot spotify_tracks_snapshot %}

{%- set snapshot_query -%}
    select *
    from {{ ref('dim_tracks') }}
{%- endset -%}

{{ config(
    target_schema='snapshots',
    unique_key='track_id',
    strategy='check',
    check_cols=['track_name', 'track_popularity', 'album_id', 'album_name', 'artist_names']
) }}

select * from {{ ref('dim_tracks') }}

{% endsnapshot %}
