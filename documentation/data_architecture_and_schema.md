# Phase 4.1: Data Architecture and Analytical Schema

## 1. Objective

Define a reproducible pipeline that converts the two original HM Land Registry PPD annual extracts into a validated analytical model for SQL analysis and Power BI.

## 2. Technology assumptions

- Python 3 with pandas for ingestion, validation and transformation.
- MySQL 8.0 or later for relational storage and analytical SQL.
- Power BI for the interactive dashboard.
- GitHub for version-controlled scripts, SQL, documentation and reports.

MySQL 8 is an implementation assumption based on the project's existing SQL learning/tooling context. Confirm the local server version before running DDL.

## 3. Pipeline layers

1. **Raw source:** Original compressed annual CSV files. Never overwrite or edit these files.
2. **Staging:** Load all 16 source fields as text, plus source year and source filename. Preserve source values for traceability.
3. **Validation and transformation:** Parse price and transfer date, trim text, standardize empty strings to NULL in curated fields, validate allowed codes and retain rejected-row reasons where applicable.
4. **Analytical model:** Store a transaction fact table with date, district and property-type dimension keys. Keep Category A and B in the same fact table with an explicit category field, but filter Category A for all headline measures.
5. **Analysis and presentation:** Use SQL for reproducible business queries and Power BI for measures and interactive visuals.

## 4. Proposed star schema

### Fact table: fact_property_transactions

Grain: one row per unique PPD transaction record.

Measures and identifiers:
- transaction_id: source transaction identifier, unique.
- price_gbp: transaction price in GBP.
- transfer_date_key: foreign key to dim_date.
- district_key: foreign key to dim_district; nullable when district is missing.
- property_type_key: foreign key to dim_property_type.
- old_new: Y/N source indicator.
- duration: F/L source tenure indicator.
- ppd_category_type: A/B source category.
- record_status: source record status.
- source_year: annual source file year.

### Dimension: dim_date

One row per calendar date. Includes date key, full date, year, quarter, month number, month name and year-month label. The key is YYYYMMDD.

### Dimension: dim_district

One row per distinct district and county combination. Retain county because district names may not be globally unique. Include a stable surrogate district_key and a unique constraint on district_name + county_name. Missing district values are not inserted as a named district; fact district_key remains NULL and reporting should show a separate Not stated bucket.

### Dimension: dim_property_type

| Code | Label |
|---|---|
| D | Detached |
| S | Semi-detached |
| T | Terraced |
| F | Flats/Maisonettes |
| O | Other |

Category A validation found only D/S/T/F in the supplied extracts. Category B includes O and other property types. Do not drop O from the shared dimension.

## 5. Category handling

- Preserve both A and B records in staging and the fact table.
- The default reporting population is Category A.
- Category B analysis must be separately labelled and must not be mixed into Category A headline KPIs.
- Property type O is not equivalent to Category B.

## 6. Data treatment

- Keep original source files unchanged.
- Preserve transaction_id and source_year for lineage.
- Parse price into an integer GBP type (the source price is recorded in whole pounds).
- Parse date_of_transfer into DATE.
- Trim surrounding whitespace in text fields.
- Convert blank optional text fields to NULL in curated data; do not impute SAON or locality.
- Validate property_type, old_new, duration, ppd_category_type and record_status against the documented code lists.
- Do not automatically delete low/high positive prices.
- Keep rejected rows and rejection reasons available for reconciliation rather than silently discarding them.
- Do not include full granular address fields in the initial Power BI model. District-level geography is the approved primary grain. Review address-data permitted-use terms before publishing more granular information.

## 7. Reconciliation checks

At each stage, record:
- Source row count by year.
- Staging row count by year.
- Valid and rejected row counts by year and reason.
- Fact row count by year and category.
- Distinct transaction_id count and duplicate count.
- Null district count.
- Minimum and maximum transfer date.
- Minimum and maximum price.
- Category A and B counts.

Expected baseline source counts from the completed first audit:
- 2024: 932,974 rows.
- 2025: 1,004,363 rows.
- Category A: 764,804 in 2024 and 831,521 in 2025.
- Category B: 168,170 in 2024 and 172,842 in 2025.

These are reconciliation baselines for the currently analysed extracts. If the source files are updated, re-run the audit and refresh the baselines rather than hardcoding them as permanent truths.

## 8. Implementation sequence

1. Confirm MySQL server version and local environment.
2. Create database and staging/fact/dimension tables using sql/01_create_schema.sql.
3. Load annual source files into staging.
4. Run staging validation and produce rejected-row report.
5. Populate dimensions.
6. Populate fact table and reconcile row counts.
7. Create SQL views or queries for the approved KPIs.
8. Connect Power BI to the analytical tables/views.

## 9. Not in scope yet

- Predictive price modelling.
- Automated outlier removal.
- External data enrichment.
- Address-level public display.
- Treating raw transaction median change as official house-price inflation.
