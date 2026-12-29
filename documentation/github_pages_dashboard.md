# Interactive GitHub Pages dashboard

The repository root hosts a static, three-page dashboard:
- Market Overview
- District Analysis
- Segments & Data Quality

## Architecture

The browser loads `dashboard-data.json` and renders interactive Plotly charts. GitHub Pages is static hosting and cannot connect to a private/local MySQL server. Data is therefore exported locally from the approved Phase 4.3 MySQL views.

## Refresh the dashboard data

From the repository root, with the `py39` environment active and `mysql-connector-python` installed:

```bash
python scripts/05_export_dashboard_data.py
```

The script prompts for the local MySQL password (it is not stored in the repository). It reads analytical views only and writes `dashboard-data.json`. Review the generated JSON before publishing; it contains aggregated analytical outputs, not transaction-level address records.

Then commit and push the refreshed JSON:

```bash
git add dashboard-data.json
git commit -m "Refresh dashboard analytical data"
git push origin main
```

## Publish with GitHub Pages

The repository includes `.github/workflows/pages.yml`. In GitHub:
1. Open **Settings → Pages**.
2. Under **Build and deployment**, set **Source** to **GitHub Actions**.
3. Open **Actions** and confirm the Pages workflow completes.

Expected site address:
`https://murtazahussain72.github.io/Real-Estate-Market-Intelligence/`

## Analytical safeguards

- Category A is the primary population for headline residential metrics.
- Category B is a separate exploratory population.
- District price ranking requires at least 100 Category A transactions in a district-year.
- "Not stated" geography is not ranked as a named district.
- Property type O remains Other.
- Low/high prices are not automatically removed.
- Transaction counts are not labelled as demand; raw annual price comparisons are not a like-for-like house-price index.

## Attribution

Contains HM Land Registry data © Crown copyright and database right 2021. Licensed under the Open Government Licence v3.0. Review HM Land Registry's current address-data conditions before publishing address-level information.
