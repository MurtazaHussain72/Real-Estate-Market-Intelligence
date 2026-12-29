-- Phase 4.3: SQL Business Analysis Layer
-- MySQL 8.0+
-- Run after sql/01_create_schema.sql and scripts/04_transform_load_model.py.
-- All headline residential-market views use Category A only.
-- Category B is exposed separately and is never blended into Category A KPIs.
--
-- Median values are calculated with ROW_NUMBER() and COUNT() window functions.
-- District medians are retained for reconciliation, but ranking eligibility
-- requires >= 100 Category A transactions per district-year.
-- "Not stated" geography is retained but excluded from named-district rankings.
-- No positive-price records are deleted or automatically excluded as outliers.

USE real_estate_market_intelligence;

-- 1. Enriched analytical base: one row per transaction in the fact table.
CREATE OR REPLACE VIEW v_ppd_transactions_enriched AS
SELECT
    f.transaction_id,
    f.price_gbp,
    d.full_date AS transfer_date,
    d.calendar_year,
    d.quarter_number,
    d.month_number,
    d.month_name,
    d.`year_month`,
    f.source_year,
    COALESCE(di.district_name, 'Not stated') AS district_name,
    COALESCE(di.county_name, '') AS county_name,
    pt.property_type_key,
    pt.property_type_name,
    f.old_new,
    CASE f.old_new
        WHEN 'Y' THEN 'New-build'
        WHEN 'N' THEN 'Established'
        ELSE 'Unknown'
    END AS property_age_status,
    f.duration,
    CASE f.duration
        WHEN 'F' THEN 'Freehold'
        WHEN 'L' THEN 'Leasehold'
        ELSE 'Unknown'
    END AS tenure_type,
    f.ppd_category_type,
    f.record_status
FROM fact_property_transactions AS f
INNER JOIN dim_date AS d
    ON f.transfer_date_key = d.date_key
LEFT JOIN dim_district AS di
    ON f.district_key = di.district_key
INNER JOIN dim_property_type AS pt
    ON f.property_type_key = pt.property_type_key;

-- 2. Primary residential population.
CREATE OR REPLACE VIEW v_category_a_transactions AS
SELECT *
FROM v_ppd_transactions_enriched
WHERE ppd_category_type = 'A';

-- 3. Separate exploratory population.
CREATE OR REPLACE VIEW v_category_b_transactions AS
SELECT *
FROM v_ppd_transactions_enriched
WHERE ppd_category_type = 'B';

-- 4. Annual Category A headline metrics: count, mean and median.
CREATE OR REPLACE VIEW v_category_a_year_summary AS
SELECT
    calendar_year,
    COUNT(*) AS transaction_count,
    ROUND(AVG(price_gbp), 2) AS mean_price_gbp,
    ROUND(
        AVG(
            CASE
                WHEN row_num IN (
                    FLOOR((record_count + 1) / 2),
                    FLOOR((record_count + 2) / 2)
                )
                THEN price_gbp
            END
        ),
        2
    ) AS median_price_gbp
FROM (
    SELECT
        calendar_year,
        price_gbp,
        ROW_NUMBER() OVER (
            PARTITION BY calendar_year
            ORDER BY price_gbp, transaction_id
        ) AS row_num,
        COUNT(*) OVER (
            PARTITION BY calendar_year
        ) AS record_count
    FROM v_category_a_transactions
) AS ranked
GROUP BY calendar_year;

-- 5. Monthly Category A activity, based on transfer completion date.
CREATE OR REPLACE VIEW v_category_a_monthly_activity AS
SELECT
    calendar_year,
    DATE_FORMAT(transfer_date, '%Y-%m-01') AS month_start,
    `year_month`,
    COUNT(*) AS transaction_count,
    ROUND(AVG(price_gbp), 2) AS mean_price_gbp
FROM v_category_a_transactions
GROUP BY calendar_year, month_start, `year_month`;

-- 6. Category A property-type summary by year.
-- Property type O is retained as a residual category, not silently dropped.
CREATE OR REPLACE VIEW v_category_a_property_type_year AS
SELECT
    calendar_year,
    property_type_key,
    property_type_name,
    COUNT(*) AS transaction_count,
    ROUND(
        100.0 * COUNT(*) /
        NULLIF(SUM(COUNT(*)) OVER (PARTITION BY calendar_year), 0),
        2
    ) AS transaction_share_pct,
    ROUND(AVG(price_gbp), 2) AS mean_price_gbp,
    ROUND(
        AVG(
            CASE
                WHEN row_num IN (
                    FLOOR((record_count + 1) / 2),
                    FLOOR((record_count + 2) / 2)
                )
                THEN price_gbp
            END
        ),
        2
    ) AS median_price_gbp
FROM (
    SELECT
        calendar_year,
        property_type_key,
        property_type_name,
        price_gbp,
        ROW_NUMBER() OVER (
            PARTITION BY calendar_year, property_type_key
            ORDER BY price_gbp, transaction_id
        ) AS row_num,
        COUNT(*) OVER (
            PARTITION BY calendar_year, property_type_key
        ) AS record_count
    FROM v_category_a_transactions
) AS ranked
GROUP BY calendar_year, property_type_key, property_type_name;

-- 7. Category A district-year activity and median price.
-- Includes "Not stated" for full reconciliation.
CREATE OR REPLACE VIEW v_category_a_district_year AS
SELECT
    calendar_year,
    district_name,
    county_name,
    COUNT(*) AS transaction_count,
    ROUND(AVG(price_gbp), 2) AS mean_price_gbp,
    ROUND(
        AVG(
            CASE
                WHEN row_num IN (
                    FLOOR((record_count + 1) / 2),
                    FLOOR((record_count + 2) / 2)
                )
                THEN price_gbp
            END
        ),
        2
    ) AS median_price_gbp,
    CASE
        WHEN district_name <> 'Not stated'
         AND COUNT(*) >= 100 THEN 1
        ELSE 0
    END AS eligible_for_district_ranking
FROM (
    SELECT
        calendar_year,
        district_name,
        county_name,
        price_gbp,
        ROW_NUMBER() OVER (
            PARTITION BY calendar_year, district_name, county_name
            ORDER BY price_gbp, transaction_id
        ) AS row_num,
        COUNT(*) OVER (
            PARTITION BY calendar_year, district_name, county_name
        ) AS record_count
    FROM v_category_a_transactions
) AS ranked
GROUP BY calendar_year, district_name, county_name;

-- 8. Named districts eligible for median-price rankings (>= 100 transactions).
CREATE OR REPLACE VIEW v_category_a_district_price_ranking AS
SELECT
    calendar_year,
    district_name,
    county_name,
    transaction_count,
    median_price_gbp,
    eligible_for_district_ranking
FROM v_category_a_district_year
WHERE eligible_for_district_ranking = 1;

-- 9. District and property-type detail for geographic/segment comparisons.
CREATE OR REPLACE VIEW v_category_a_district_property_type AS
SELECT
    calendar_year,
    district_name,
    county_name,
    property_type_key,
    property_type_name,
    COUNT(*) AS transaction_count,
    ROUND(AVG(price_gbp), 2) AS mean_price_gbp,
    ROUND(
        AVG(
            CASE
                WHEN row_num IN (
                    FLOOR((record_count + 1) / 2),
                    FLOOR((record_count + 2) / 2)
                )
                THEN price_gbp
            END
        ),
        2
    ) AS median_price_gbp
FROM (
    SELECT
        calendar_year,
        district_name,
        county_name,
        property_type_key,
        property_type_name,
        price_gbp,
        ROW_NUMBER() OVER (
            PARTITION BY
                calendar_year, district_name, county_name, property_type_key
            ORDER BY price_gbp, transaction_id
        ) AS row_num,
        COUNT(*) OVER (
            PARTITION BY
                calendar_year, district_name, county_name, property_type_key
        ) AS record_count
    FROM v_category_a_transactions
) AS ranked
GROUP BY
    calendar_year, district_name, county_name,
    property_type_key, property_type_name;

-- 10. New-build vs established: count, share and price by year/property type.
CREATE OR REPLACE VIEW v_category_a_new_build_summary AS
SELECT
    calendar_year,
    property_type_key,
    property_type_name,
    old_new,
    property_age_status,
    COUNT(*) AS transaction_count,
    ROUND(
        100.0 * COUNT(*) /
        NULLIF(SUM(COUNT(*)) OVER (
            PARTITION BY calendar_year, property_type_key
        ), 0),
        2
    ) AS share_within_property_type_pct,
    ROUND(AVG(price_gbp), 2) AS mean_price_gbp,
    ROUND(
        AVG(
            CASE
                WHEN row_num IN (
                    FLOOR((record_count + 1) / 2),
                    FLOOR((record_count + 2) / 2)
                )
                THEN price_gbp
            END
        ),
        2
    ) AS median_price_gbp
FROM (
    SELECT
        calendar_year,
        property_type_key,
        property_type_name,
        old_new,
        property_age_status,
        price_gbp,
        ROW_NUMBER() OVER (
            PARTITION BY calendar_year, property_type_key, old_new
            ORDER BY price_gbp, transaction_id
        ) AS row_num,
        COUNT(*) OVER (
            PARTITION BY calendar_year, property_type_key, old_new
        ) AS record_count
    FROM v_category_a_transactions
) AS ranked
GROUP BY
    calendar_year, property_type_key, property_type_name,
    old_new, property_age_status;

-- 11. Freehold vs leasehold: count, share and price by year/property type.
CREATE OR REPLACE VIEW v_category_a_tenure_summary AS
SELECT
    calendar_year,
    property_type_key,
    property_type_name,
    duration,
    tenure_type,
    COUNT(*) AS transaction_count,
    ROUND(
        100.0 * COUNT(*) /
        NULLIF(SUM(COUNT(*)) OVER (
            PARTITION BY calendar_year, property_type_key
        ), 0),
        2
    ) AS share_within_property_type_pct,
    ROUND(AVG(price_gbp), 2) AS mean_price_gbp,
    ROUND(
        AVG(
            CASE
                WHEN row_num IN (
                    FLOOR((record_count + 1) / 2),
                    FLOOR((record_count + 2) / 2)
                )
                THEN price_gbp
            END
        ),
        2
    ) AS median_price_gbp
FROM (
    SELECT
        calendar_year,
        property_type_key,
        property_type_name,
        duration,
        tenure_type,
        price_gbp,
        ROW_NUMBER() OVER (
            PARTITION BY calendar_year, property_type_key, duration
            ORDER BY price_gbp, transaction_id
        ) AS row_num,
        COUNT(*) OVER (
            PARTITION BY calendar_year, property_type_key, duration
        ) AS record_count
    FROM v_category_a_transactions
) AS ranked
GROUP BY
    calendar_year, property_type_key, property_type_name,
    duration, tenure_type;

-- 12. Category B exploratory annual summary. Never use as Category A KPI.
CREATE OR REPLACE VIEW v_category_b_year_property_type AS
SELECT
    calendar_year,
    property_type_key,
    property_type_name,
    COUNT(*) AS transaction_count,
    ROUND(AVG(price_gbp), 2) AS mean_price_gbp
FROM v_category_b_transactions
GROUP BY calendar_year, property_type_key, property_type_name;

-- 13. Category A vs B counts by year, with separate columns.
CREATE OR REPLACE VIEW v_ppd_category_year_comparison AS
SELECT
    calendar_year,
    SUM(CASE WHEN ppd_category_type = 'A' THEN 1 ELSE 0 END)
        AS category_a_transactions,
    SUM(CASE WHEN ppd_category_type = 'B' THEN 1 ELSE 0 END)
        AS category_b_transactions,
    COUNT(*) AS all_category_transactions
FROM v_ppd_transactions_enriched
GROUP BY calendar_year;

-- 14. District activity change between 2024 and 2025.
-- Percentage change is null where the 2024 base is zero.
CREATE OR REPLACE VIEW v_category_a_district_activity_change AS
SELECT
    district_name,
    county_name,
    SUM(CASE WHEN calendar_year = 2024 THEN transaction_count ELSE 0 END)
        AS transactions_2024,
    SUM(CASE WHEN calendar_year = 2025 THEN transaction_count ELSE 0 END)
        AS transactions_2025,
    SUM(CASE WHEN calendar_year = 2025 THEN transaction_count ELSE 0 END)
      - SUM(CASE WHEN calendar_year = 2024 THEN transaction_count ELSE 0 END)
        AS transaction_count_change,
    ROUND(
        100.0 * (
            SUM(CASE WHEN calendar_year = 2025 THEN transaction_count ELSE 0 END)
          - SUM(CASE WHEN calendar_year = 2024 THEN transaction_count ELSE 0 END)
        ) / NULLIF(
            SUM(CASE WHEN calendar_year = 2024 THEN transaction_count ELSE 0 END),
            0
        ),
        2
    ) AS transaction_pct_change
FROM v_category_a_district_year
GROUP BY district_name, county_name;

-- 15. Price percentile position within each year.
-- This is a review aid only. It does not delete or label any record as invalid.
-- Business-selected low/high review cut-offs should be documented separately.
CREATE OR REPLACE VIEW v_category_a_price_percentile AS
SELECT
    transaction_id,
    calendar_year,
    transfer_date,
    district_name,
    property_type_key,
    property_type_name,
    price_gbp,
    PERCENT_RANK() OVER (
        PARTITION BY calendar_year
        ORDER BY price_gbp
    ) AS price_percentile_rank
FROM v_category_a_transactions;

-- End of Phase 4.3 view definitions.
