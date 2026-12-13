with logs as (
    select * from {{ ref('stg_campaign_logs') }}
),

companies as (
    select company_key, company_name, is_unsubscribed
    from {{ ref('stg_companies') }}
),

geography as (
    select geo_key, country_name, continent
    from {{ ref('stg_geography') }}
),

sectors as (
    select sector_key, sector_name
    from {{ ref('stg_sectors') }}
),

dates as (
    select date_key, full_date, year, month
    from {{ ref('stg_dates') }}
)

select
    logs.log_key,
    logs.company_key,
    companies.company_name,
    companies.is_unsubscribed,
    geography.country_name,
    geography.continent,
    sectors.sector_name,
    dates.full_date as sent_date,
    dates.year as sent_year,
    dates.month as sent_month,
    logs.status,
    logs.email_used,
    logs.last_sent_at,
    logs.next_allowed_at
from logs
left join companies on logs.company_key = companies.company_key
left join geography on logs.geo_key = geography.geo_key
left join sectors on logs.sector_key = sectors.sector_key
left join dates on logs.sent_date_key = dates.date_key
