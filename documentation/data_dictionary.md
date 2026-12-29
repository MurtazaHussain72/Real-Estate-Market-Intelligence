# HM Land Registry Price Paid Data: Data Dictionary

**Source:** HM Land Registry, Price Paid Data (PPD)  
**Files in this project:** `pp-2024.csv.gz`, `pp-2025.csv.gz`  
**Structure:** Headerless CSV, 16 fields, comma-delimited, gzip-compressed.

HM Land Registry publishes the fields in a fixed order and does not include column headers in the raw files. The names below follow the official PPD field order.

| Position | Project field name | Official field | Meaning | Observed values / notes |
|---:|---|---|---|---|
| 1 | `transaction_id` | Transaction unique identifier | Unique reference generated for each published sale record. | UUID-like identifier. |
| 2 | `price` | Price | Sale price stated on the transfer deed, in GBP. | Positive integer values in the supplied files. |
| 3 | `date_of_transfer` | Date of Transfer | Completion date stated on the transfer deed. | `YYYY-MM-DD 00:00` in supplied files. |
| 4 | `postcode` | Postcode | Postcode used at the time of the original transaction. | Can be blank; historical postcodes are not retrospectively reallocated in PPD. |
| 5 | `property_type` | Property Type | Broad property classification. | `D` Detached; `S` Semi-detached; `T` Terraced; `F` Flats/Maisonettes; `O` Other. |
| 6 | `old_new` | Old/New | Indicates whether the property is newly built or established. | `Y` Newly built; `N` Established. Applies to residential and non-residential transactions. |
| 7 | `duration` | Duration | Tenure type. | `F` Freehold; `L` Leasehold. HM Land Registry does not record leases of 7 years or less in PPD. |
| 8 | `paon` | PAON | Primary Addressable Object Name, typically a house number or name. | May be blank. |
| 9 | `saon` | SAON | Secondary Addressable Object Name, used to identify a sub-building or individual unit. | Often blank where no sub-building identifier applies. |
| 10 | `street` | Street | Street name. | May be blank. |
| 11 | `locality` | Locality | Locality within the postal address. | Often blank; do not automatically treat this as a defect. |
| 12 | `town_city` | Town/City | Town or city in the address. | Text category. |
| 13 | `district` | District | District in the address. | Text category. |
| 14 | `county` | County | County in the address. | Text category. |
| 15 | `ppd_category_type` | PPD Category Type | Type of Price Paid transaction. | `A` Standard PPD; `B` Additional PPD. Category A covers single residential properties sold for full market value. Category B includes additional transaction types such as buy-to-lets where identifiable, repossessions/power-of-sale transactions, transfers to non-private individuals, and transactions classed as property type Other. HM Land Registry notes these transaction types are not separately identifiable within B. |
| 16 | `record_status` | Record Status | Monthly-file indicator for additions, changes and deletions. | `A` Addition; `C` Change; `D` Delete. The supplied annual files contain only `A`; confirm applicability before using this as a filter. |

## Important interpretation notes

1. **Transaction date vs publication/registration date:** The date field is the transfer deed completion date, not the date HM Land Registry received or published the record. Yearly files are collated by transaction/deed date and can be updated as records are amended.
2. **Coverage:** PPD covers property sales in England and Wales that are sold for value and lodged with HM Land Registry, subject to published exclusions. It is not a complete census of every property transfer.
3. **Property type:** Bungalows are not a separate category. End-of-terrace homes are included in Terraced. `Other` is a broad residual category and should be investigated before making residential-only claims.
4. **New-build flag:** The Old/New field applies to residential and non-residential transactions, so it should not be interpreted without considering transaction category and property type.
5. **Address fields:** Blank SAON and Locality values can be structurally normal. Missingness should be assessed by field meaning, not treated as a blanket cleaning error.
6. **Category scope:** For this project's primary residential-market analysis, Category A is the recommended starting population because HM Land Registry defines it as single residential properties sold for full market value. Category B should be profiled separately and excluded from primary residential KPIs unless a clearly defined analytical question justifies its inclusion. This is a project scope decision, not a claim that every Category B record is invalid.
7. **Licence and attribution:** HM Land Registry requires attribution when publishing PPD. Address data in PPD also carries separate Royal Mail/Ordnance Survey permitted-use conditions. Review the current official terms before publishing address-level data or repurposing it beyond residential property price information services.

## Official references

- [HM Land Registry: About the Price Paid Data](https://www.gov.uk/guidance/about-the-price-paid-data)
- [HM Land Registry: Price Paid Data downloads and permitted use](https://www.gov.uk/government/statistical-data-sets/price-paid-data-downloads)
