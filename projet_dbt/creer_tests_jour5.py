# À lancer depuis le dossier projet_dbt : python creer_tests_jour5.py
from pathlib import Path

staging = """version: 2

models:
  - name: stg_companies
    description: "Entreprises (une ligne par entreprise), nettoyées depuis RAW/warehouse."
    columns:
      - name: company_key
        description: "Clé de substitution de l'entreprise."
        tests: [unique, not_null]
      - name: company_name
        tests: [not_null]

  - name: stg_geography
    description: "Pays et villes."
    columns:
      - name: geo_key
        tests: [unique, not_null]

  - name: stg_sectors
    description: "Secteurs d'activité."
    columns:
      - name: sector_key
        tests: [unique, not_null]
      - name: sector_name
        tests: [not_null]

  - name: stg_dates
    description: "Calendrier."
    columns:
      - name: date_key
        tests: [unique, not_null]

  - name: stg_campaign_logs
    description: "Journal des envois de campagnes (une ligne par envoi)."
    columns:
      - name: log_key
        tests: [unique, not_null]
      - name: company_key
        description: "Entreprise ciblée."
        tests:
          - not_null
          - relationships:
              arguments:
                to: ref('stg_companies')
                field: company_key
      - name: sector_key
        tests:
          - relationships:
              arguments:
                to: ref('stg_sectors')
                field: sector_key
      - name: geo_key
        tests:
          - relationships:
              arguments:
                to: ref('stg_geography')
                field: geo_key
"""

marts = """version: 2

models:
  - name: int_campaign_logs_enriched
    description: "Logs d'envoi enrichis (entreprise, pays, secteur, date)."
    columns:
      - name: log_key
        tests: [unique, not_null]

  - name: mart_companies
    description: "Table finale des entreprises."
    columns:
      - name: company_key
        tests: [unique, not_null]

  - name: mart_campaigns_by_sector_month
    description: "Nombre d'envois et d'entreprises par secteur, mois et statut."
    columns:
      - name: nb_logs
        tests: [not_null]

  - name: fct_campaign_logs
    description: "Table de faits incrémentale des envois."
    columns:
      - name: log_key
        tests: [unique, not_null]
"""

Path("models/staging/_staging.yml").write_text(staging, encoding="utf-8")
Path("models/marts/_marts.yml").write_text(marts, encoding="utf-8")
print("OK : models/staging/_staging.yml et models/marts/_marts.yml créés")
