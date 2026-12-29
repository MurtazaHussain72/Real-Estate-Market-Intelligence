# Analytical Scope Decision

**Project:** Residential Property Market Intelligence  
**Decision ID:** AD-001  
**Status:** Approved  
**Decision date:** 29 December 2026

## Decision

Use **PPD Category A (Standard Price Paid Data)** as the primary population for residential-market KPIs, the main Python/SQL analysis and headline dashboard metrics.

Use **PPD Category B (Additional Price Paid Data)** as a separate exploratory population. Do not combine Category B records into primary residential KPIs or headline comparisons by default.

## Rationale

HM Land Registry defines Category A as Standard PPD, covering single residential properties sold for full market value. Category B is Additional PPD and includes several other transaction types whose specific reasons are not separately identifiable within the category.

Keeping the categories separate improves interpretability and reduces the risk of treating unlike transaction types as one homogeneous residential market population.

## Implementation rules

1. Preserve both categories in the raw source data.
2. Create a clearly named Category A primary analytical dataset/view.
3. Create a separate Category B exploratory dataset/view.
4. Show the category scope and record count in analysis outputs.
5. Do not describe Category B records as invalid; they are simply outside the primary population for this project's main residential KPIs.
6. Validate property-type values and other fields within Category A. Category A scope does not remove the need for field-level quality checks.
7. If a future business question requires Category B, analyse it separately and label the population explicitly.

## Impact

- Main KPIs and 2024 vs 2025 comparisons: Category A only.
- Main property type, new-build, tenure and geographic analysis: Category A only.
- Category B: separate exploratory section/report, not merged into the main headline KPIs.
- Raw data: unchanged and retained for traceability.

## Review trigger

Revisit this decision only if a clearly stated business question requires Additional PPD or HM Land Registry changes its published category definitions.

## Reference

[HM Land Registry: About the Price Paid Data](https://www.gov.uk/guidance/about-the-price-paid-data)
