select
    geo_key,
    city,
    country_name,
    continent,
    trim(iso_code) as iso_code
from {{ source('warehouse', 'dim_geography') }}
