select
    company_key,
    nk_company_id as company_id,
    company_name,
    website_url,
    lower(email_frequency) as email_frequency,
    is_unsubscribed,
    {{ array_count('emails') }} as email_count,
    {{ array_count('phones') }} as phone_count,
    created_at
from {{ source('warehouse', 'dim_companies') }}