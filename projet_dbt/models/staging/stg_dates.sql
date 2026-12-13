select
    date_key,
    full_date,
    year,
    quarter,
    month,
    is_weekend
from {{ source('warehouse', 'dim_date') }}
