with track_dates as (
    select distinct
        date_trunc('day', added_at)::date as date_day
    from {{ ref('stg_spotify__tracks') }}
    where added_at is not null
)

select
    to_char(date_day, 'YYYYMMDD') as date_key,
    date_day,
    date_day as date_value,
    extract(year from date_day)::integer as year,
    extract(month from date_day)::integer as month,
    extract(day from date_day)::integer as day,
    to_char(date_day, 'Dy') as day_name,
    to_char(date_day, 'Mon') as month_name,
    extract(quarter from date_day)::integer as quarter
from track_dates
