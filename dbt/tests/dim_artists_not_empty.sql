select count(*) as row_count
from {{ ref('dim_artists') }}
having count(*) = 0
