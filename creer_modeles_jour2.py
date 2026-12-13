"""Jour 2 : crée les fichiers du projet dbt (sources, staging, intermediate, marts).

À lancer DEPUIS le dossier du projet dbt (celui qui contient dbt_project.yml) :
    cd C:\\Users\\USER\\Documents\\DataEngeneer\\dbt_formation\\projet_dbt
    python ..\\creer_modeles_jour2.py

Il supprime l'exemple généré par 'dbt init' (models/example), écrit les modèles
ci-dessous et remplace le bloc 'models:' de dbt_project.yml.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

PROJET = "projet_dbt"

FICHIERS: dict[str, str] = {
    "models/staging/_sources.yml": """version: 2

sources:
  - name: warehouse
    description: Schéma en étoile construit par l'ETL des semaines 7-8.
    schema: warehouse
    tables:
      - name: dim_companies
      - name: dim_date
      - name: dim_geography
      - name: dim_sectors
      - name: fact_campaign_logs
""",
    "models/staging/stg_companies.sql": """select
    company_key,
    nk_company_id as company_id,
    company_name,
    website_url,
    lower(email_frequency) as email_frequency,
    is_unsubscribed,
    coalesce(cardinality(emails), 0) as email_count,
    coalesce(cardinality(phones), 0) as phone_count,
    created_at
from {{ source('warehouse', 'dim_companies') }}
""",
    "models/staging/stg_geography.sql": """select
    geo_key,
    city,
    country_name,
    continent,
    trim(iso_code) as iso_code
from {{ source('warehouse', 'dim_geography') }}
""",
    "models/staging/stg_sectors.sql": """select
    sector_key,
    sector_name
from {{ source('warehouse', 'dim_sectors') }}
""",
    "models/staging/stg_dates.sql": """select
    date_key,
    full_date,
    year,
    quarter,
    month,
    is_weekend
from {{ source('warehouse', 'dim_date') }}
""",
    "models/staging/stg_campaign_logs.sql": """select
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
""",
    "models/intermediate/int_campaign_logs_enriched.sql": """with logs as (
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
""",
    "models/marts/mart_campaigns_by_sector_month.sql": """select
    sector_name,
    sent_year,
    sent_month,
    status,
    count(*) as nb_logs,
    count(distinct company_key) as nb_companies
from {{ ref('int_campaign_logs_enriched') }}
group by sector_name, sent_year, sent_month, status
""",
    "models/marts/mart_companies.sql": """with companies as (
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
""",
}

BLOC_MODELS = f"""models:
  {PROJET}:
    staging:
      +materialized: view
    intermediate:
      +materialized: view
    marts:
      +materialized: table
"""


def main() -> None:
    projet_yml = Path("dbt_project.yml")
    if not projet_yml.exists():
        sys.exit("dbt_project.yml introuvable : lance le script depuis le dossier projet_dbt.")

    texte = projet_yml.read_text(encoding="utf-8")
    if f"name: '{PROJET}'" not in texte and f'name: "{PROJET}"' not in texte:
        sys.exit(f"Le projet n'a pas le nom '{PROJET}' : vérifie dbt_project.yml avant de continuer.")

    # Les fichiers d'abord : si une erreur survient, dbt_project.yml reste intact.
    exemple = Path("models/example")
    if exemple.exists():
        shutil.rmtree(exemple)
        print("Supprimé : models/example")

    for chemin, contenu in FICHIERS.items():
        cible = Path(chemin)
        cible.parent.mkdir(parents=True, exist_ok=True)
        cible.write_text(contenu, encoding="utf-8", newline="\n")
        print(f"Écrit    : {chemin}")

    # Remplace tout ce qui suit la ligne 'models:' (le bloc de l'exemple).
    debut = texte.find("\nmodels:")
    if debut == -1:
        sys.exit("Bloc 'models:' introuvable dans dbt_project.yml : modifie-le à la main.")
    projet_yml.write_text(texte[: debut + 1] + BLOC_MODELS, encoding="utf-8", newline="\n")
    print("Mis à jour : dbt_project.yml (bloc models)")


if __name__ == "__main__":
    main()
