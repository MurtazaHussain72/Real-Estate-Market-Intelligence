-- Phase 4.2: Clean and load the analytical model
-- Project: Residential Property Market Intelligence
-- Database: real_estate_market_intelligence
-- MySQL: 8.0+
--
-- Purpose:
--   1. Populate the date dimension from validated staging dates.
--   2. Populate the district dimension using district + county.
--   3. Populate the transaction fact table with typed and standardized values.
--
-- Design rules:
--   - Never modify or delete rows from stg_ppd_raw.
--   - Preserve Category A and Category B in the fact table.
--   - Empty optional text fields are normalized to NULL in the fact table
--     where a nullable field exists; district is represented in the dimension.
--   - Do not remove positive-price outliers.
--   - The fact table uses transaction_id as its primary key. Global duplicate
--     validation was completed on the current staging load before this script.
--
-- IMPORTANT:
--   Run this script only after 01_create_schema.sql and staging validation.
--   It is designed to be rerunnable for dimensions and to avoid re-inserting
--   transactions already present in the fact table.

USE real_estate_market_intelligence;

-- ---------------------------------------------------------------------------
-- 0. Pre-load reconciliation / safety checks
-- ---------------------------------------------------------------------------

SELECT
    COUNT(*) AS staging_records,
    SUM(transaction_id IS NULL OR TRIM(transaction_id) = '') AS missing_transaction_ids,
    SUM(price IS NULL OR TRIM(price) = '' OR TRIM(price) NOT REGEXP '^[0-9]+$'
        OR CAST(TRIM(price) AS UNSIGNED) = 0) AS invalid_prices,
    SUM(date_of_transfer IS NULL OR
        STR_TO_DATE(TRIM(date_of_transfer), '%Y-%m-%d %H:%i') IS NULL) AS invalid_dates,
    SUM(property_type IS NULL OR TRIM(property_type) NOT IN ('D','S','T','F','O')) AS invalid_property_types,
    SUM(old_new IS NULL OR TRIM(old_new) NOT IN ('Y','N')) AS invalid_old_new,
    SUM(duration IS NULL OR TRIM(duration) NOT IN ('F','L')) AS invalid_duration,
    SUM(ppd_category_type IS NULL OR TRIM(ppd_category_type) NOT IN ('A','B')) AS invalid_categories,
    SUM(record_status IS NULL OR TRIM(record_status) NOT IN ('A','C','D')) AS invalid_record_statuses
FROM stg_ppd_raw;

-- Expected from the validated current source load:
-- staging_records = 1,937,337
-- all invalid/missing counts above = 0
--
-- Stop and investigate if any invalid count is non-zero. The INSERT below
-- intentionally does not silently discard invalid records.

-- ---------------------------------------------------------------------------
-- 1. Populate dim_date
-- ---------------------------------------------------------------------------

INSERT INTO dim_date (
    date_key,
    full_date,
    calendar_year,
    quarter_number,
    month_number,
    month_name,
    `year_month`
)
SELECT DISTINCT
    CAST(DATE_FORMAT(parsed.transfer_date, '%Y%m%d') AS UNSIGNED) AS date_key,
    parsed.transfer_date AS full_date,
    YEAR(parsed.transfer_date) AS calendar_year,
    QUARTER(parsed.transfer_date) AS quarter_number,
    MONTH(parsed.transfer_date) AS month_number,
    DATE_FORMAT(parsed.transfer_date, '%M') AS month_name,
    DATE_FORMAT(parsed.transfer_date, '%Y-%m') AS year_month
FROM (
    SELECT DISTINCT
        DATE(STR_TO_DATE(TRIM(date_of_transfer), '%Y-%m-%d %H:%i')) AS transfer_date
    FROM stg_ppd_raw
    WHERE date_of_transfer IS NOT NULL
      AND STR_TO_DATE(TRIM(date_of_transfer), '%Y-%m-%d %H:%i') IS NOT NULL
) AS parsed
ON DUPLICATE KEY UPDATE
    full_date = VALUES(full_date),
    calendar_year = VALUES(calendar_year),
    quarter_number = VALUES(quarter_number),
    month_number = VALUES(month_number),
    month_name = VALUES(month_name),
    `year_month` = VALUES(`year_month`);

-- ---------------------------------------------------------------------------
-- 2. Populate dim_district
--    District + county is the natural combination because district names
--    can repeat across counties. Empty district is retained as Not stated.
-- ---------------------------------------------------------------------------

INSERT INTO dim_district (district_name, county_name)
SELECT DISTINCT
    COALESCE(NULLIF(UPPER(TRIM(district)), ''), 'Not stated') AS district_name,
    COALESCE(NULLIF(UPPER(TRIM(county)), ''), '') AS county_name
FROM stg_ppd_raw
ON DUPLICATE KEY UPDATE
    district_name = VALUES(district_name);

-- ---------------------------------------------------------------------------
-- 3. Populate fact_property_transactions
-- ---------------------------------------------------------------------------

INSERT INTO fact_property_transactions (
    transaction_id,
    price_gbp,
    transfer_date_key,
    district_key,
    property_type_key,
    old_new,
    duration,
    ppd_category_type,
    record_status,
    source_year
)
SELECT
    TRIM(s.transaction_id) AS transaction_id,
    CAST(TRIM(s.price) AS UNSIGNED) AS price_gbp,
    CAST(DATE_FORMAT(
        DATE(STR_TO_DATE(TRIM(s.date_of_transfer), '%Y-%m-%d %H:%i')),
        '%Y%m%d'
    ) AS UNSIGNED) AS transfer_date_key,
    d.district_key,
    UPPER(TRIM(s.property_type)) AS property_type_key,
    UPPER(TRIM(s.old_new)) AS old_new,
    UPPER(TRIM(s.duration)) AS duration,
    UPPER(TRIM(s.ppd_category_type)) AS ppd_category_type,
    UPPER(TRIM(s.record_status)) AS record_status,
    s.source_year
FROM stg_ppd_raw AS s
INNER JOIN dim_date AS dt
    ON dt.date_key = CAST(DATE_FORMAT(
        DATE(STR_TO_DATE(TRIM(s.date_of_transfer), '%Y-%m-%d %H:%i')),
        '%Y%m%d'
    ) AS UNSIGNED)
LEFT JOIN dim_district AS d
    ON d.district_name =
        COALESCE(NULLIF(UPPER(TRIM(s.district)), ''), 'Not stated')
   AND d.county_name =
        COALESCE(NULLIF(UPPER(TRIM(s.county)), ''), '')
INNER JOIN dim_property_type AS pt
    ON pt.property_type_key = UPPER(TRIM(s.property_type))
LEFT JOIN fact_property_transactions AS existing
    ON existing.transaction_id = TRIM(s.transaction_id)
WHERE s.transaction_id IS NOT NULL
  AND TRIM(s.transaction_id) <> ''
  AND s.price IS NOT NULL
  AND TRIM(s.price) REGEXP '^[0-9]+$'
  AND CAST(TRIM(s.price) AS UNSIGNED) > 0
  AND STR_TO_DATE(TRIM(s.date_of_transfer), '%Y-%m-%d %H:%i') IS NOT NULL
  AND UPPER(TRIM(s.property_type)) IN ('D','S','T','F','O')
  AND UPPER(TRIM(s.old_new)) IN ('Y','N')
  AND UPPER(TRIM(s.duration)) IN ('F','L')
  AND UPPER(TRIM(s.ppd_category_type)) IN ('A','B')
  AND UPPER(TRIM(s.record_status)) IN ('A','C','D')
  AND existing.transaction_id IS NULL;

-- ---------------------------------------------------------------------------
-- 4. Post-load reconciliation
-- ---------------------------------------------------------------------------

SELECT
    (SELECT COUNT(*) FROM stg_ppd_raw) AS staging_records,
    (SELECT COUNT(*) FROM fact_property_transactions) AS fact_records,
    (SELECT COUNT(*) FROM dim_date) AS date_dimension_records,
    (SELECT COUNT(*) FROM dim_district) AS district_dimension_records,
    (SELECT COUNT(*) FROM dim_property_type) AS property_type_dimension_records;

SELECT
    source_year,
    ppd_category_type,
    COUNT(*) AS transaction_count
FROM fact_property_transactions
GROUP BY source_year, ppd_category_type
ORDER BY source_year, ppd_category_type;

-- Expected fact total on the first successful load: 1,937,337.
-- Expected year/category counts:
-- 2024 A 764,804 | 2024 B 168,170
-- 2025 A 831,521 | 2025 B 172,842
--
-- If fact_records is below staging_records, investigate the pre-load checks
-- and dimension joins before proceeding to analytical views or Power BI.
