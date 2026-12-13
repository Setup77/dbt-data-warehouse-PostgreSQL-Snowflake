# dbt Data Warehouse : PostgreSQL → Snowflake

Projet de la formation Data Engineer (semaines 12 à 14). Un entrepôt en étoile
sur PostgreSQL est exporté, chargé dans Snowflake, puis transformé avec dbt Core
sur les deux moteurs à partir d'un seul code source.

## Architecture

```
PostgreSQL (schéma warehouse, étoile)
        │  export CSV (COPY ... TO STDOUT)
        ▼
Snowflake  ANALYTICS.RAW   (stage interne + COPY INTO)
        │  dbt
        ▼
ANALYTICS.DBT_DEV
  staging (vues)  →  intermediate (vue)  →  marts (tables)  +  fct (incrémental)
```

## Contenu

- `projet_dbt/` : projet dbt (modèles, macros, tests, documentation)
- `colonnes_vs_lignes.py` : démonstration stockage en lignes (CSV) vs en colonnes (Parquet)
- `exporter_warehouse.py` : export des 5 tables du schéma `warehouse` en CSV
- `snowflake_jour3.sql` : création du warehouse, des schémas, des tables, du stage et du chargement

## Modèles dbt

| Couche | Modèles | Matérialisation |
|---|---|---|
| staging | `stg_companies`, `stg_geography`, `stg_sectors`, `stg_dates`, `stg_campaign_logs` | vue |
| intermediate | `int_campaign_logs_enriched` | vue |
| marts | `mart_companies`, `mart_campaigns_by_sector_month` | table |
| marts | `fct_campaign_logs` | incrémental (`unique_key = log_key`) |

Le même code tourne sur PostgreSQL et Snowflake : `target.type` sélectionne le
schéma des sources, et la macro `array_count` gère la différence de syntaxe
(`cardinality` sur PostgreSQL, `array_size(split(...))` sur Snowflake).

## Qualité des données

25 tests dbt : `unique`, `not_null`, `relationships` (intégrité référentielle
entre les logs et les dimensions) et `accepted_values` sur le statut.

## Résultats

- Stockage : CSV 53,3 Mo contre Parquet 3,0 Mo sur 1 M de lignes.
- Chargement Snowflake : 89 entreprises, 90 logs, comptages identiques à PostgreSQL.
- Coût du module : 0,27 crédit Snowflake consommé (quota du moniteur : 20).

## Lancer le projet

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install dbt-core~=1.12.0 dbt-postgres dbt-snowflake

# Secrets : variables d'environnement, jamais dans le dépôt
$env:PGPASSWORD = Read-Host "Mot de passe PostgreSQL"
$env:SNOWFLAKE_PASSWORD = Read-Host "Mot de passe Snowflake"

cd projet_dbt
dbt build --target dev          # PostgreSQL
dbt build --target snowflake    # Snowflake
dbt docs generate --target snowflake
dbt docs serve --port 8080
```

Le fichier `~/.dbt/profiles.yml` (hors dépôt) contient les cibles `dev` et
`snowflake`, avec les mots de passe lus via `env_var(...)`.

## Sécurité

- Aucun secret dans le dépôt (variables d'environnement, `profiles.yml` hors dépôt).
- Warehouse Snowflake X-Small avec auto-suspend et moniteur de ressources.
- Compte d'essai : l'authentification par mot de passe est encore acceptée.
  Pour un compte payant, prévoir la MFA ou une paire de clés.
