select
    sector_name,
    sent_year,
    sent_month,
    status,
    count(*) as nb_logs,
    count(distinct company_key) as nb_companies
from {{ ref('int_campaign_logs_enriched') }}
group by sector_name, sent_year, sent_month, status
