select count(*) as row_count
from {{ ref('fact_track_metrics') }}
having count(*) = 0
