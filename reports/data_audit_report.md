# Phase 1: Initial Data Audit

**Project:** Residential Property Market Intelligence  
**Dataset:** HM Land Registry Price Paid Data (PPD)  
**Audit status:** Initial structural and profiling audit completed  
**Files inspected:** `pp-2024.csv.gz`, `pp-2025.csv.gz`

## 1. Executive summary

Both compressed files were successfully read as headerless, 16-column CSV datasets. The supplied files contain:

| Metric | 2024 | 2025 |
|---|---:|---:|
| Transaction records | 932,974 | 1,004,363 |
| Columns | 16 | 16 |
| Distinct nonblank postcodes | 526,649 | 561,746 |
| Distinct districts | 318 | 318 |
| Distinct counties | 113 | 113 |
| Distinct towns/cities | 1,144 | 1,147 |
| Earliest transfer date | 2024-01-01 | 2025-01-01 |
| Latest transfer date | 2024-12-31 | 2025-12-31 |
| Duplicate transaction IDs | 0 | 0 |
| Exact duplicate rows | 0 | 0 |
| Invalid transfer dates | 0 | 0 |
| Non-numeric prices | 0 | 0 |
| Prices less than or equal to zero | 0 | 0 |

Combined volume: **1,937,337 transaction records**.

## 2. Price profile (all supplied records; not yet a final residential-only scope)

| Metric | 2024 | 2025 |
|---|---:|---:|
| Minimum price | £1 | £1 |
| 25th percentile | £181,000 | £187,500 |
| Median | £280,000 | £285,000 |
| Mean | £400,645.05 | £394,167.96 |
| 75th percentile | £425,000 | £430,000 |
| 95th percentile | £885,000 | £870,000 |
| 99th percentile | £2,025,000 | £1,890,000 |
| Maximum | £180,000,000 | £793,020,000 |
| Records below £1,000 | 568 | 627 |

### Early year-over-year comparison

- Record count increased by 71,389, or approximately **7.65%**.
- Median transaction price increased by £5,000, or approximately **1.79%**.
- Mean transaction price decreased by approximately £6,477, or **1.62%**.

These are descriptive comparisons of the supplied annual extracts. They are **not** yet a like-for-like house-price index or proof of market-wide price appreciation. Transaction mix, geography, property type, category scope and unusually high/low records can affect averages.

## 3. Blank-value profile

| Field | 2024 blank | 2024 % | 2025 blank | 2025 % |
|---|---:|---:|---:|---:|
| Postcode | 2,735 | 0.293% | 2,590 | 0.258% |
| SAON | 810,164 | 86.837% | 883,134 | 87.930% |
| Street | 14,977 | 1.605% | 16,695 | 1.662% |
| Locality | 578,523 | 62.009% | 616,135 | 61.346% |

The other 12 fields had no blank strings in the supplied files. SAON and Locality missingness is not automatically a data-quality defect: both are optional address components in many records. Postcode and Street missingness need further investigation in context.

## 4. Category distributions

### Property type

| Code | Meaning | 2024 records | 2025 records |
|---|---|---:|---:|
| S | Semi-detached | 252,417 | 277,137 |
| T | Terraced | 250,324 | 273,697 |
| D | Detached | 211,748 | 233,922 |
| F | Flats/Maisonettes | 164,136 | 166,607 |
| O | Other | 54,349 | 53,000 |

### Other categorical fields

| Field | Code | Meaning | 2024 | 2025 |
|---|---|---|---:|---:|
| Old/New | N | Established | 843,050 | 930,153 |
| Old/New | Y | Newly built | 89,924 | 74,210 |
| Duration | F | Freehold | 717,524 | 782,359 |
| Duration | L | Leasehold | 215,450 | 222,004 |
| PPD category | A | Standard | 764,804 | 831,521 |
| PPD category | B | Additional | 168,170 | 172,842 |
| Record status | A | Addition | 932,974 | 1,004,363 |

## 5. Data-quality observations

### Checks passed in the initial audit

- Both files parse into exactly 16 fields per row.
- No blank transaction identifiers.
- No duplicate transaction identifiers within either annual file.
- No exact duplicate rows within either annual file.
- All prices parse as numeric values.
- All transfer dates parse successfully and fall within the corresponding calendar year.
- No zero or negative prices were found.

### Items requiring investigation before cleaning

1. **Very low prices:** 568 records in 2024 and 627 in 2025 are below £1,000. Do not delete automatically; inspect category, property type, addresses and source context.
2. **Extreme high prices:** Maximum prices are £180 million in 2024 and £793.02 million in 2025. Investigate these records and their transaction categories before deciding whether they are valid, unusual or unsuitable for specific visual scales.
3. **Category B scope:** Additional PPD has a different transaction definition from Standard PPD. Decide and document the inclusion rule for the main residential-market analysis.
4. **Property type O:** The residual Other category requires careful interpretation. Do not automatically describe every O record as a conventional residential home.
5. **Missing address components:** Distinguish optional fields (SAON, Locality) from fields needed for geographic grouping (Postcode, District, County).
6. **Annual extract versioning:** Record the exact download date/source version in project metadata. Annual files may be refreshed; preserve file hashes to make the audit reproducible.

## 6. Scope and methodological cautions

- HM Land Registry describes PPD as information on property sales in England and Wales that are sold for value and lodged for registration, subject to exclusions.
- The transfer date is the completion date on the deed, not the date the transaction was registered or published.
- PPD excludes certain transactions, including sales not lodged for registration and transfers not made for value. Therefore, this dataset is not a complete record of every property transfer.
- Raw counts and median/mean prices are transaction-based. They should not be interpreted as a repeat-sales index.
- The current audit describes the complete supplied extracts. The primary analysis population has **not yet** been finalized.

## 7. Source and reproducibility metadata

| File | Compressed size | SHA-256 |
|---|---:|---|
| `pp-2024.csv.gz` | 29,686,280 bytes | `4e0a57a30c2e0657b63ceb9c5e6cfe65f608b5038c154d7195faadfc1482a029` |
| `pp-2025.csv.gz` | 32,006,462 bytes | `07ed2005ac3914077819fc191fb8fd45a9f53303254b4276664d3bbbaea39f9a` |

Audit script: `scripts/01_data_audit.py`  
Data dictionary: `documentation/data_dictionary.md`

## 8. Next steps

1. Confirm the exact official source/download date for both annual extracts.
2. Review the data dictionary and category definitions.
3. Profile low-price and high-price records with their category/type/address context.
4. Decide the primary analytical scope (especially Category A/B and Property Type O).
5. Only then design cleaning rules and create a processed dataset.

## Official sources

- [HM Land Registry: About the Price Paid Data](https://www.gov.uk/guidance/about-the-price-paid-data)
- [HM Land Registry: Price Paid Data downloads, licence and attribution](https://www.gov.uk/government/statistical-data-sets/price-paid-data-downloads)
