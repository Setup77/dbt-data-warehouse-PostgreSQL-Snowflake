select
    sector_key,
    sector_name
from {{ source('warehouse', 'dim_sectors') }}
