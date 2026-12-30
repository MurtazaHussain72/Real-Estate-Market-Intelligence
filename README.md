# Residential Property Market Intelligence

**An end-to-end data analytics project using HM Land Registry Price Paid Data (PPD) for England and Wales (2024–2025).**

The project explores residential property transaction patterns, compares annual market activity, investigates district-level and property-segment differences, and presents the findings through an interactive web dashboard.

> **Live dashboard:** [Open Residential Property Market Intelligence](https://murtazahussain72.github.io/Real-Estate-Market-Intelligence/)

Generative AI was used as an analysis and development assistant. Data transformations, analytical decisions, SQL outputs and dashboard behaviour were checked against the source data and project rules.

---

## Project at a glance

| Item | Details |
|---|---|
| Domain | Residential real estate / property market analytics |
| Geography | England and Wales |
| Period | Calendar years 2024 and 2025 |
| Primary dataset | HM Land Registry Price Paid Data |
| Primary population | Category A (Standard PPD) |
| Exploratory population | Category B (Additional PPD), analysed separately |
| Geographic analysis | District, with county retained for context |
| Core tools | Python, Pandas, MySQL 8, SQL, JavaScript, Plotly.js |
| Dashboard hosting | GitHub Pages |

## Business objective

Turn large-scale property transaction records into understandable market intelligence. The analysis focuses on:

- How recorded residential transaction volumes and prices vary between 2024 and 2025.
- Which districts have the highest observed median transaction prices.
- Where the largest recorded transaction volumes are concentrated.
- Which districts experienced the largest percentage and absolute changes in transaction activity.
- How property type, new-build status and tenure relate to the observed transaction mix and prices.
- How Category B records differ from the primary Category A population.

## Interactive dashboard

The dashboard is organised into three analytical pages:

### 1. Market Overview
- Recorded Category A transaction count.
- Mean and median transaction prices.
- Year-on-year median price comparison.
- Monthly transaction activity.
- Property-type mix and median price by property type.

### 2. District Analysis
- Highest median-price districts, with a minimum threshold of 100 Category A transactions per district-year.
- Highest-volume districts.
- District-level change in recorded transaction activity between 2024 and 2025.

### 3. Segments & Data Quality
- New-build versus established transactions.
- Freehold versus leasehold transaction mix.
- Observed median prices by property type and build status.
- Separate exploratory view of Category B records.
- Visible data-quality and interpretation guardrails.

**Dashboard interaction:** Year filters update the relevant charts. The “Where activity shifted” chart is intentionally a fixed 2024-versus-2025 comparison, so it does not change when the district page year selector changes.

## Dashboard preview

Explore the live dashboard or preview the three main analytical pages below.

### Market Overview
![Market Overview dashboard](assets/Screenshots/market-overview.png)

*Headline Category A metrics, monthly transaction activity, property mix and median price by property type.*

### District Analysis
![District Analysis dashboard](assets/Screenshots/district-analysis.png)

*District-level median price leaders, transaction concentration and changes in recorded activity between 2024 and 2025.*

### Segments & Data Quality
![Segments and Data Quality dashboard](assets/Screenshots/segments-quality.png)

*New-build and tenure mix, segment median prices, separate Category B exploration and data-quality guardrails.*

## Data and analytical scope

The project uses HM Land Registry Price Paid Data for 2024 and 2025. The annual source extracts contain 16 fields and are supplied as compressed CSV files.

| Population | 2024 records loaded | 2025 records loaded | Total |
|---|---:|---:|---:|
| Category A | 764,804 | 831,521 | 1,596,325 |
| Category B | 168,170 | 172,842 | 341,012 |
| **All loaded records** | **932,974** | **1,004,363** | **1,937,337** |

Category A is the primary population for headline residential-market metrics. Category B is retained for separate exploration and is not blended into Category A KPIs.

See:
- [Analytical Scope Decision](documentation/analytical_scope_decision.md)
- [Data Dictionary](documentation/data_dictionary.md)
- [Category-wise Data Quality Profile](reports/category_quality_profile.md)
- [Domain Research Notes](documentation/domain_research_notes.md)

## Data pipeline and architecture

The workflow moves from source files to a relational analytical model and then to a static dashboard data snapshot.

```text
HM Land Registry PPD extracts (2024 and 2025)
                    |
                    v
        Python data audit and profiling
                    |
                    v
          MySQL staging tables
                    |
                    v
       Python transformation and loading
                    |
                    v
       MySQL analytical star schema
                    |
                    v
        SQL business analysis views
                    |
                    v
       Python dashboard-data exporter
                    |
                    v
          dashboard-data.json
                    |
                    v
      HTML + CSS + JavaScript + Plotly
                    |
                    v
              GitHub Pages
```

GitHub Pages serves static files and does not connect to the local MySQL database. The Python exporter queries the validated SQL views and writes an aggregated JSON snapshot for the browser dashboard. Database credentials are entered locally and are not stored in the published dashboard.

More detail: [Data Architecture and Schema](documentation/data_architecture_and_schema.md), [SQL Business Analysis](documentation/phase_4_3_sql_business_analysis.md), and [GitHub Pages Dashboard](documentation/github_pages_dashboard.md).

## Technology stack

| Layer | Tools |
|---|---|
| Data processing | Python 3.9, Pandas, NumPy |
| Database | MySQL 8 |
| Data modelling and analysis | SQL, analytical views, star schema |
| Dashboard | HTML, CSS, JavaScript, Plotly.js |
| Hosting and deployment | GitHub Pages, GitHub Actions |
| Development support | Generative AI-assisted coding and analysis, with validation |

## Repository structure

```text
.
├── .github/workflows/          # GitHub Pages deployment workflow
├── assets/
│   ├── Screenshots/            # Dashboard page previews
│   ├── dashboard.css           # Dashboard styling
│   └── dashboard.js            # Dashboard rendering and interactions
├── documentation/
│   ├── analytical_scope_decision.md
│   ├── business_understanding_and_kpi_framework.md
│   ├── data_architecture_and_schema.md
│   ├── data_dictionary.md
│   ├── domain_research_notes.md
│   ├── github_pages_dashboard.md
│   └── phase_4_3_sql_business_analysis.md
├── reports/                    # Audit and data-quality reports
├── scripts/
│   ├── 01_data_audit.py
│   ├── 02_category_quality_profile.py
│   ├── 03_load_staging.py
│   ├── 04_transform_load_model.py
│   └── 05_export_dashboard_data.py
├── sql/                        # Schema and business-analysis SQL
├── dashboard-data.json         # Aggregated dashboard data snapshot
├── index.html                  # Dashboard entry point
├── pp-2024.csv.gz              # 2024 source extract
├── pp-2025.csv.gz              # 2025 source extract
└── README.md
```

## Reproducing the workflow

The project uses a local MySQL 8 database. Configure the connection locally; do not commit passwords or other credentials.

1. Install the Python dependencies required by the scripts.
2. Run the data audit and category-quality profile scripts.
3. Create the MySQL schema using the SQL files in `sql/`.
4. Load the source extracts into staging and run the transformation script.
5. Execute the business-analysis SQL to create the analytical views.
6. Export the dashboard snapshot:

```bash
python scripts/05_export_dashboard_data.py
```

7. Review the generated `dashboard-data.json`, then commit and push the approved snapshot to update the published dashboard.

For the detailed setup and implementation notes, use the documentation linked above.

## Selected analytical guardrails

- Category A and Category B remain separate analytical populations.
- Median transaction price is the primary price measure; mean price is supporting context.
- District median-price rankings require at least 100 Category A transactions in the district-year group. Transaction counts are displayed alongside rankings.
- “Not stated” district records are retained for reconciliation but excluded from named district rankings.
- Property type `O` is retained as **Other**.
- Positive-price outliers are flagged for review, not automatically deleted.
- The district activity-shift view compares 2024 with 2025 and is not a year-specific snapshot.
- Transaction counts represent recorded registrations, not total housing demand.
- Observed median transaction prices are not an official House Price Index (HPI).
- Descriptive comparisons do not establish causation, affordability, property value or investment returns.

## Data source and attribution

**Source:** [HM Land Registry Price Paid Data](https://www.gov.uk/government/statistical-data-sets/price-paid-data-downloads). See also [About the Price Paid Data](https://www.gov.uk/guidance/about-the-price-paid-data).

**Attribution:** Contains HM Land Registry data © Crown copyright and database right 2021. This data is licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).

HM Land Registry applies additional conditions to the use of address data, including Royal Mail and Ordnance Survey address data. Review the current official terms before reusing or publishing address-level information. This project dashboard presents aggregated analytical outputs rather than address-level records.

## Project status

| Phase | Status |
|---|---|
| 1. Data understanding and audit | Completed |
| 2. Domain research | Completed |
| 3. Business understanding and KPI framework | Completed |
| 4.1. MySQL schema and staging load | Completed |
| 4.2. Python transformation and analytical model | Completed |
| 4.3. SQL business analysis | Completed |
| 4.4. Interactive dashboard and GitHub Pages deployment | Completed |
| 5. Dashboard quality assurance | Completed |

---

**Project focus:** Demonstrating an end-to-end analytics workflow, from raw public data and data modelling to SQL-driven insights and a deployed interactive dashboard.
