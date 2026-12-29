# Category-wise Data Quality Profile

## Scope
- Category A (Standard PPD) is the primary residential-analysis population.
- Category B (Additional PPD) is a separate exploratory population.
- Price thresholds are screening flags, not automatic exclusion rules.

## Price and volume summary

| Year | Category | Records | Share of file | Median | Mean | Min | Max |
|---:|:---:|---:|---:|---:|---:|---:|---:|
| 2024 | A | 764,804 | 81.975% | £291,000 | £369,895 | £1 | £74,933,000 |
| 2024 | B | 168,170 | 18.025% | £215,000 | £540,490 | £100 | £180,000,000 |
| 2025 | A | 831,521 | 82.791% | £299,999 | £373,075 | £1 | £53,000,000 |
| 2025 | B | 172,842 | 17.209% | £215,000 | £495,643 | £100 | £793,020,000 |

## Price screening

| Year | Category | Below £1,000 | Above £5m | Above £10m |
|---:|:---:|---:|---:|---:|
| 2024 | A | 2 | 514 | 119 |
| 2024 | B | 566 | 2,094 | 1,045 |
| 2025 | A | 7 | 452 | 87 |
| 2025 | B | 620 | 1,739 | 843 |

Nearly all sub-£1,000 records are in Category B. Category A has 2 such records in 2024 and 7 in 2025. These are retained for investigation, not automatically removed.

## Missing address-field values

| Year | Category | Postcode blank | SAON blank | Street blank | Locality blank |
|---:|:---:|---:|---:|---:|---:|
| 2024 | A | 163 (0.021%) | 671,720 (87.829%) | 10,419 (1.362%) | 465,039 (60.805%) |
| 2024 | B | 2,572 (1.529%) | 138,444 (82.324%) | 4,558 (2.710%) | 113,484 (67.482%) |
| 2025 | A | 204 (0.025%) | 738,947 (88.867%) | 11,862 (1.427%) | 499,294 (60.046%) |
| 2025 | B | 2,386 (1.381%) | 144,187 (83.421%) | 4,833 (2.796%) | 116,841 (67.600%) |

SAON and locality are often blank. These fields are not required for every transaction, so blank values alone should not trigger deletion or imputation.

## Categorical and structural checks

- Category A has only property types D, S, T and F in both extracts. Category A type O count: **0** in 2024 and **0** in 2025.
- Category B contains all five property types, including O. Therefore Category B is not synonymous with property type O.
- Both categories contain only expected old/new codes (Y/N), tenure codes (F/L), and record status A in these annual files.
- Transfer dates cover the full expected calendar year in each file.
- Invalid dates: 0; dates outside the expected year: 0.
- Invalid numeric prices: 0; zero or negative prices: 0.
- No unexpected property-type, old/new, duration, category or record-status codes were found.

## Extreme-value investigation

| Year | Category | Highest recorded price | Property type | Broad location |
|---:|:---:|---:|:---:|---|
| 2024 | A | £74.933m | F | City of Westminster, London |
| 2024 | B | £180m | O | Camden, London |
| 2025 | A | £53m | D | Camden, London |
| 2025 | B | £793.02m | O | City of Westminster, London |

The largest values in Category B are predominantly property type O. However, Category A also contains high-value records, so the rule cannot be “remove all high prices.” A threshold such as £5m or £10m is a review trigger only. Check transaction context and address/property details before any exclusion decision.

## Initial validation decisions

1. Keep Category A and B separate in analytical tables, measures and dashboard KPIs.
2. Use Category A as the primary residential-market population.
3. Keep Category B available for separate exploratory analysis.
4. Preserve missing optional address fields unless a specific analysis needs them.
5. Flag prices below £1,000 and above £5m for contextual review; do not auto-delete.
6. No structural date, numeric-price or expected-code failures were detected in these extracts.

## Limitations

This is a structural and distributional validation, not a legal review. The data alone does not establish whether an individual transaction is an arm's-length market sale, whether it covers multiple assets, or whether an extreme price is erroneous.


## Detailed categorical composition

| Year | Category | D | S | T | F | O |
|---:|:---:|---:|---:|---:|---:|---:|
| 2024 | A | 199,772 | 227,224 | 204,313 | 133,495 | 0 |
| 2024 | B | 11,976 | 25,193 | 46,011 | 30,641 | 54,349 |
| 2025 | A | 221,553 | 250,764 | 224,093 | 135,111 | 0 |
| 2025 | B | 12,369 | 26,373 | 49,604 | 31,496 | 53,000 |

| Year | Category | Established N | New Y | Freehold F | Leasehold L |
|---:|:---:|---:|---:|---:|---:|
| 2024 | A | 691,633 | 73,171 | 596,105 | 168,699 |
| 2024 | B | 151,417 | 16,753 | 121,419 | 46,751 |
| 2025 | A | 770,664 | 60,857 | 657,625 | 173,896 |
| 2025 | B | 159,489 | 13,353 | 124,734 | 48,108 |

## Low-price breakdown by property type

| Year | Category | Below £1,000 by type |
|---:|:---:|---|
| 2024 | A | F: 2 |
| 2024 | B | O: 566 |
| 2025 | A | F: 4; S: 2; D: 1 |
| 2025 | B | O: 620 |

## Additional interpretation

- In Category A, the median increased from £291,000 in 2024 to £299,999 in 2025 (+3.09%). This is an unadjusted transaction-level median comparison, not a like-for-like house price index.
- Category B's mean is much higher than its median in both years (£540,490 vs £215,000 in 2024; £495,643 vs £215,000 in 2025), consistent with a highly right-skewed distribution.
- Category A's 2024 maximum (£74.933m) is a flat/maisonette record; the 2025 maximum (£53m) is detached. This is another reason not to define a universal high-price deletion rule.
- The Category B top 5 values in both years are all type O, but Category B overall also includes D/S/T/F records. Category B must not be treated as synonymous with O.
