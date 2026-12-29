# Residential Property Market Intelligence

**Using Generative AI for Real Estate Data Analysis, Business Insights and Interactive Visualization**

An end-to-end analytics project using HM Land Registry Price Paid Data (PPD) for England and Wales. Generative AI is used as an analysis and development assistant; analytical decisions and outputs are validated against the source data.

## Project objective

Explore residential property transaction patterns, compare annual market activity, investigate geographic and property-type differences, and publish an interactive dashboard supported by reproducible Python/SQL analysis.

## Approved analytical scope

- **Category A (Standard PPD):** Primary population for residential-market KPIs, core analysis and headline dashboard metrics.
- **Category B (Additional PPD):** Separate exploratory population. It is not mixed into primary residential KPIs by default.

The decision and implementation rules are documented in [Analytical Scope Decision](documentation/analytical_scope_decision.md).

## Current project status

| Phase | Status |
|---|---|
| 1. Data understanding and initial audit | Initial audit and Category A/B technical validation completed |
| 2. Data research and supporting sources | Next |
| 3. Business understanding and KPI design | Not started |
| 4. AI-assisted Python and SQL analysis | Not started |
| 5. Evidence-based insights | Not started |
| 6. Interactive dashboard | Not started |
| 7. Quality assurance | Not started |
| 8. Documentation and GitHub Pages | In progress |

## Repository structure

```text
data/
  raw/                  # Optional local location for compressed source files
  processed/
documentation/
  analytical_scope_decision.md
  data_dictionary.md
notebooks/
reports/
  data_audit_report.md
  category_quality_profile.md
scripts/
  01_data_audit.py
  02_category_quality_profile.py
sql/
dashboard/
pp-2024.csv.gz
pp-2025.csv.gz
```

The audit script checks `data/raw/` first and then the repository root, so it works with the current placement of the two compressed files.

## Data source

HM Land Registry Price Paid Data:
- [About the Price Paid Data](https://www.gov.uk/guidance/about-the-price-paid-data)
- [Downloads, permitted use and attribution](https://www.gov.uk/government/statistical-data-sets/price-paid-data-downloads)

The supplied annual extracts contain 16 headerless fields. See [the project data dictionary](documentation/data_dictionary.md).

**Required attribution when publishing PPD:**  
Contains HM Land Registry data © Crown copyright and database right 2021. This data is licensed under the Open Government Licence v3.0.

Address data in PPD is also subject to separate permitted-use conditions for Royal Mail and Ordnance Survey address data. The official terms permit address data for personal/non-commercial use and for display in residential property price information services; other uses may require permission. Review the current terms before publishing address-level information.

## Category-wise quality validation

The Category A/B technical profile is documented in [Category-wise Data Quality Profile](reports/category_quality_profile.md). Re-run it with:

```bash
python scripts/02_category_quality_profile.py
```

The script generates `reports/category_quality_profile.json` and `reports/category_quality_profile.md`. Low and high prices are flagged for review, not automatically removed.

## Reproducibility

Install the dependency:

```bash
pip install pandas
```

Run the first-pass audit from the repository root:

```bash
python scripts/01_data_audit.py
```

The script writes a machine-readable audit summary to `reports/data_audit_results.json`.

## Analytical principles

- Preserve raw source files.
- Use Category A for primary residential-market KPIs and Category B for separate exploratory analysis.
- Document all cleaning rules and assumptions.
- Do not remove outliers without investigation.
- Treat optional address fields differently from required analytical fields.
- Validate AI-generated code and interpretations.
- Do not claim causation from descriptive comparisons.
- Cite HM Land Registry and include required attribution.

## License

Source data is made available by HM Land Registry under the Open Government Licence v3.0, subject to the additional address-data conditions described by HM Land Registry. Project code and documentation licensing can be specified separately.

## Business understanding and KPI framework

Phase 3 stakeholder needs, business problem statements, business questions, KPI definitions, guardrails and proposed dashboard structure are documented in [Business Understanding and KPI Framework](documentation/business_understanding_and_kpi_framework.md).

Phase 3 has been finalized with the general market-research audience, district-level geography, approved business requirements and a KPI dictionary in [Business Understanding and KPI Framework](documentation/business_understanding_and_kpi_framework.md).

## Data architecture and schema

Phase 4.1 pipeline design and MySQL star-schema proposal: [Data Architecture and Schema](documentation/data_architecture_and_schema.md). Initial MySQL DDL: [sql/01_create_schema.sql](sql/01_create_schema.sql).
