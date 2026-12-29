# Phase 1: Initial Data Audit

**Project:** Residential Property Market Intelligence  
**Dataset:** HM Land Registry Price Paid Data (PPD)  
**Audit status:** Initial structural and profiling audit completed  
**Files inspected:** `pp-2024.csv.gz`, `pp-2025.csv.gz`

## 1. Executive summary

Both compressed files were successfully read as headerless, 16-column CSV datasets.

| Metric | 2024 | 2025 |
|---|---:|---:|
| Transaction records (all PPD categories) | 932,974 | 1,004,363 |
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

## 2. All-record price profile

The following profile includes both Standard (A) and Additional (B) PPD records. It is useful for describing the supplied files but is not the primary residential-market population.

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

### All-record year-over-year comparison

- Record count increased by 71,389, or approximately **7.65%**.
- Median transaction price increased by £5,000, or approximately **1.79%**.
- Mean transaction price decreased by approximately £6,477, or **1.62%**.

These are descriptive comparisons of all supplied records, not a like-for-like house-price index or proof of market-wide price appreciation.

## 3. Category A vs Category B: key scope finding

HM Land Registry defines Category A as Standard PPD, covering single residential properties sold for full market value. Category B is Additional PPD and includes several other transaction types; the underlying transaction reasons are not separately identifiable within Category B.

| Category | 2024 records | 2025 records |
|---|---:|---:|
| A: Standard PPD | 764,804 | 831,521 |
| B: Additional PPD | 168,170 | 172,842 |

The observed property-type distribution confirms why this distinction matters: every `O` (Other) record in the supplied files is Category B. Category B also contains records with D, S, T and F property types, so it cannot be treated as a simple synonym for `Other`.

### Category A-only baseline

For the primary residential-market analysis, Category A is the recommended starting population.

| Metric | 2024 Category A | 2025 Category A |
|---|---:|---:|
| Transactions | 764,804 | 831,521 |
| Median price | £291,000 | £299,999 |
| Mean price | £369,895.02 | £373,075.16 |

Within Category A:
- Transaction count increased by approximately **8.72%**.
- Median transaction price increased by approximately **3.09%**.
- Mean transaction price increased by approximately **0.86%**.

These are still unadjusted transaction-level comparisons. Changes in the mix of locations and property types can affect the results. They must not be presented as a like-for-like house-price index.

**Proposed scope decision:** Use Category A as the primary dataset for residential-market KPIs and dashboard headline metrics. Keep Category B in a separate exploratory appendix or analysis section, with its limitations clearly labelled. Confirm this scope before the cleaning phase.

## 4. Blank-value profile (all records)

| Field | 2024 blank | 2024 % | 2025 blank | 2025 % |
|---|---:|---:|---:|---:|
| Postcode | 2,735 | 0.293% | 2,590 | 0.258% |
| SAON | 810,164 | 86.837% | 883,134 | 87.930% |
| Street | 14,977 | 1.605% | 16,695 | 1.662% |
| Locality | 578,523 | 62.009% | 616,135 | 61.346% |

The other 12 fields had no blank strings in the supplied files. SAON and Locality missingness is not automatically a data-quality defect: both are optional address components in many records. Postcode and Street missingness need further investigation in context.

## 5. Category distributions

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
| Record status | A | Addition | 932,974 | 1,004,363 |

## 6. Data-quality observations

### Checks passed in the initial audit

- Both files parse into exactly 16 fields per row.
- No blank transaction identifiers.
- No duplicate transaction identifiers within either annual file.
- No exact duplicate rows within either annual file.
- All prices parse as numeric values.
- All transfer dates parse successfully and fall within the corresponding calendar year.
- No zero or negative prices were found.

### Items requiring investigation before cleaning

1. **Very low prices:** 568 records in 2024 and 627 in 2025 are below £1,000 across all categories. Do not delete automatically; inspect category, property type, addresses and source context.
2. **Extreme high prices:** Maximum prices are £180 million in 2024 and £793.02 million in 2025. Investigate these records and their transaction categories before deciding whether they are valid, unusual or unsuitable for specific visual scales.
3. **Category B scope:** Keep Additional PPD separate from the primary residential analysis unless an explicit question justifies its use.
4. **Property type O:** The residual Other category requires careful interpretation; in these extracts, all O records are in Category B.
5. **Missing address components:** Distinguish optional fields (SAON, Locality) from fields needed for geographic grouping (Postcode, District, County).
6. **Annual extract versioning:** Record the exact download date/source version in project metadata. Annual files may be refreshed; preserve file hashes to make the audit reproducible.

## 7. Scope and methodological cautions

- HM Land Registry PPD contains property sales in England and Wales that are sold for value and lodged for registration, subject to exclusions.
- The transfer date is the completion date on the deed, not the date the transaction was registered or published.
- Annual files are collated by transaction/deed date and are updated monthly, so record the download date used for reproducibility.
- Raw counts and median/mean prices are transaction-based. They should not be interpreted as a repeat-sales index.
- Category A is the proposed primary residential-market population; Category B is kept separate pending any specific secondary analysis.

## 8. Source and reproducibility metadata

| File | Compressed size | SHA-256 |
|---|---:|---|
| `pp-2024.csv.gz` | 29,686,280 bytes | `4e0a57a30c2e0657b63ceb9c5e6cfe65f608b5038c154d7195faadfc1482a029` |
| `pp-2025.csv.gz` | 32,006,462 bytes | `07ed2005ac3914077819fc191fb8fd45a9f53303254b4276664d3bbbaea39f9a` |

Audit script: `scripts/01_data_audit.py`  
Data dictionary: `documentation/data_dictionary.md`

## 9. Next steps

1. Confirm and record the official source/download date for both annual extracts.
2. Review and approve the proposed Category A primary scope.
3. Profile low-price and high-price Category A records with transaction and property context.
4. Complete field-level validation and document cleaning rules.
5. Create the reproducible processed dataset only after scope and rules are approved.

## Official sources

- [HM Land Registry: About the Price Paid Data](https://www.gov.uk/guidance/about-the-price-paid-data)
- [HM Land Registry: Price Paid Data downloads, licence and attribution](https://www.gov.uk/government/statistical-data-sets/price-paid-data-downloads)
