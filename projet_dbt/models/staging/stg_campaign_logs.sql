select
    log_key,
    company_key,
    geo_key,
    sector_key,
    sent_date_key,
    next_allowed_date_key,
    email_used,
    status,
    last_sent_at,
    next_allowed_at
from {{ source('warehouse', 'fact_campaign_logs') }}
