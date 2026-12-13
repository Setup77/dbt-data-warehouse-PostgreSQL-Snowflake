
with companies as (
    select * from {{ ref('stg_companies') }}
),

logs as (
    select
        company_key,
        count(*) as nb_logs,
        max(last_sent_at) as last_sent_at
    from {{ ref('stg_campaign_logs') }}
    group by company_key
)

select
    companies.company_key,
    companies.company_id,
    companies.company_name,
    companies.email_frequency,
    companies.is_unsubscribed,
    companies.email_count,
    companies.phone_count,
    coalesce(logs.nb_logs, 0) as nb_logs,
    logs.last_sent_at
from companies
left join logs on companies.company_key = logs.company_key
