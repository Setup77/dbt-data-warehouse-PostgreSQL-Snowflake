{{ config(
    materialized='incremental',
    unique_key='log_key'
) }}

select
    log_key,
    company_key,
    company_name,
    sector_name,
    country_name,
    status,
    email_used,
    last_sent_at
from {{ ref('int_campaign_logs_enriched') }}

{% if is_incremental() %}
where last_sent_at > (select max(last_sent_at) from {{ this }})
{% endif %}