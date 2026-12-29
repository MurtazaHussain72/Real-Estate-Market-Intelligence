# Phase 4.3: SQL Business Analysis Layer

## Purpose

This phase creates reusable MySQL views over the validated star schema. The views translate the approved business questions and KPI definitions into consistent calculations that can be validated in SQL and later consumed by Power BI.

## Scope and calculation rules

- Category A is the primary residential-market population for headline KPIs.
- Category B is retained in separate exploratory views and is not blended into Category A metrics.
- Median transaction price is the primary price statistic; mean price is supporting context.
- Calendar year and month are derived from the transfer completion date.
- District is the primary geographic grain. County is retained to disambiguate district names.
- The `Not stated` district group is retained for reconciliation but excluded from named-district price rankings.
- District median-price ranking eligibility requires at least 100 Category A transactions per district-year. This is a project presentation rule, not an official statistical standard.
- Property type `O` is retained as Other and is not silently removed.
- Positive-price records are not automatically deleted or treated as invalid outliers.

## View catalogue

| View | Purpose |
|---|---|
| `v_ppd_transactions_enriched` | Readable transaction-level foundation with date, geography, property type, old/new, tenure and category fields |
| `v_category_a_transactions` | Primary Category A population |
| `v_category_b_transactions` | Separate Category B exploratory population |
| `v_category_a_year_summary` | Annual Category A transaction count, mean and median price |
| `v_category_a_monthly_activity` | Monthly Category A transaction activity |
| `v_category_a_property_type_year` | Property-type counts, shares, mean and median by year |
| `v_category_a_district_year` | District-year transaction counts and price statistics, including Not stated |
| `v_category_a_district_price_ranking` | Named districts eligible for median-price rankings |
| `v_category_a_district_property_type` | District and property-type transaction/price detail |
| `v_category_a_new_build_summary` | New-build versus established counts, shares and price statistics |
| `v_category_a_tenure_summary` | Freehold versus leasehold counts, shares and price statistics |
| `v_category_b_year_property_type` | Separate Category B annual/property-type exploration |
| `v_ppd_category_year_comparison` | Category A and B counts shown in separate columns |
| `v_category_a_district_activity_change` | District transaction count change from 2024 to 2025 |
| `v_category_a_price_percentile` | Within-year price percentile position for review, not automatic exclusion |

## Median calculation

MySQL does not provide a direct built-in `MEDIAN()` aggregate. The views calculate the exact sample median using `ROW_NUMBER()` and `COUNT()` window functions:

- Odd group size: select the single middle ordered price.
- Even group size: average the two middle ordered prices.
- Transaction ID is a deterministic tie-breaker when prices are equal; it does not change the median value.

## Execution

Run `sql/03_business_analysis.sql` in MySQL Workbench after Phase 4.2 ETL is complete. The script uses `CREATE OR REPLACE VIEW`; it does not insert, update or delete staging, dimension or fact records.

## Suggested smoke tests

Run these after creating the views:

```sql
SELECT * FROM v_category_a_year_summary ORDER BY calendar_year;

SELECT * FROM v_ppd_category_year_comparison ORDER BY calendar_year;

SELECT * FROM v_category_a_monthly_activity
ORDER BY calendar_year, month_start;

SELECT * FROM v_category_a_property_type_year
ORDER BY calendar_year, property_type_key;

SELECT * FROM v_category_a_district_year
ORDER BY calendar_year, district_name;

SELECT * FROM v_category_a_district_price_ranking
ORDER BY calendar_year, median_price_gbp DESC;

SELECT * FROM v_category_a_district_activity_change
ORDER BY district_name;
```

## Validation checklist

1. Annual Category A and B counts reconcile to the audited source totals.
2. Monthly Category A counts sum to the annual Category A totals.
3. Property-type counts sum to annual Category A totals, including property type O.
4. District-year counts, including Not stated, sum to annual Category A totals.
5. District rankings contain only named districts with at least 100 Category A transactions in that year.
6. Category B outputs remain separate from Category A.
7. Median values are checked against an independent calculation on a small sample.

## Interpretation guardrails

- Transaction count is recorded activity, not a direct measure of total housing demand.
- Raw median price movement is not an official or like-for-like house-price index.
- Mean price is sensitive to the high-value tail.
- District median rankings must always be shown with transaction counts.
- Category B is not a synonym for property type Other.
- Price percentile position is a screening aid, not proof that a transaction is invalid.
- PPD does not provide floor area, bedroom count, condition, lease length, ground rent, service charges or buyer income. Do not infer affordability, property valuation or investment returns from these views alone.

## Remaining work

The SQL views provide reusable outputs for the approved core business questions. After the first execution and validation, any additional outlier review bands or deeper segment cuts should be added only with explicit thresholds and documented definitions. No arbitrary outlier cutoff is imposed here.
