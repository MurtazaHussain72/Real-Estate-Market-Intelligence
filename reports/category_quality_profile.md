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
