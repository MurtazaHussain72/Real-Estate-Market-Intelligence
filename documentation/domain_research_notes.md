# Real Estate Domain Research: England and Wales

## Project context

This project studies HM Land Registry Price Paid Data (PPD) for England and Wales for calendar years 2024 and 2025. Category A is the primary residential-analysis population. Category B is retained as a separate exploratory population.

## 1. What is the real estate market?

Real estate covers land and property. Broad segments include:
- Residential: houses, flats and apartments.
- Commercial: offices, shops and other business premises.
- Industrial: factories and warehouses.
- Land: development, agricultural and other land.

This project focuses on residential property transactions. A property market is influenced by supply, demand, affordability, employment, interest rates, local amenities, transport, property characteristics and broader economic conditions. These are potential explanatory factors; PPD alone does not measure all of them.

## 2. What does HM Land Registry do?

HM Land Registry is the government department responsible for registering ownership of land and property in England and Wales. It maintains the register of title and records changes in ownership and interests such as mortgages and leases. It is not an estate agent, property developer or property valuation company.

Official source: https://www.gov.uk/government/organisations/land-registry/about

## 3. Simplified property transaction lifecycle

1. Buyer searches for a property and makes an offer.
2. Seller accepts or negotiates the offer.
3. Buyer and seller use solicitors/conveyancers for legal checks and contract preparation.
4. Contracts are exchanged; the agreement becomes legally binding.
5. Completion occurs: funds are transferred, legal transfer documents are provided and the buyer receives the keys.
6. The relevant registration application is submitted to HM Land Registry and the register is updated.

Important distinction: PPD's Date of Transfer is the completion date stated on the transfer deed. It is not the date the property was advertised, the offer accepted or the registration application processed.

Official sources:
- https://www.gov.uk/buying-a-home/transferring-ownership
- https://www.gov.uk/registering-land-or-property-with-land-registry

## 4. Freehold and leasehold

- Freehold (PPD duration F): the owner owns the property and the land it occupies outright.
- Leasehold (PPD duration L): the owner holds a right to occupy/use the property for a fixed term under a lease from the freeholder. The remaining lease term and lease conditions matter.
- Flats are commonly leasehold, but houses can also be leasehold.
- HM Land Registry does not record leases of 7 years or less in PPD.

The PPD tenure field is useful for comparing observed transactions, but it does not contain the lease length, ground rent, service charges or full lease conditions.

Official sources:
- https://www.gov.uk/leasehold-property/overview
- https://www.gov.uk/guidance/about-the-price-paid-data

## 5. Property types in PPD

| Code | Meaning | Interpretation |
|---|---|---|
| D | Detached | A house not joined to another house |
| S | Semi-detached | A house joined to one other house |
| T | Terraced | A house in a row of joined houses; end-of-terrace is included |
| F | Flats/Maisonettes | A flat or maisonette |
| O | Other | Residual category for property types not covered by D/S/T/F |

PPD does not separately identify bungalows. Category O can include unusual cases, for example a transaction comprising more than one large parcel of land. Do not interpret O as a normal fifth housing style.

Official source: https://www.gov.uk/guidance/about-the-price-paid-data

## 6. New build and established property

- Old/New = Y: newly built property.
- Old/New = N: established residential building.

The field applies to all PPD transactions, including residential and non-residential transactions. For this project, interpret it within the approved Category A population and inspect Category B separately.

PPD does not provide a full property age, construction year, condition or refurbishment history.

Official source: https://www.gov.uk/guidance/about-the-price-paid-data

## 7. Understanding PPD categories

### Category A: Standard Price Paid
Includes single residential properties sold for value. It is the primary population for this project's residential-market KPIs and main dashboard.

### Category B: Additional Price Paid
Includes additional transaction types, such as certain power-of-sale/repossessions, identifiable buy-to-let transactions, transfers to non-private individuals and transactions classified as property type O. Category B does not separately identify each reason.

Category B is not synonymous with property type O. It contains D/S/T/F records as well as O records in the project's extracts. It must remain separate from Category A headline KPIs.

Official source: https://www.gov.uk/guidance/about-the-price-paid-data

## 8. What PPD contains and does not contain

PPD contains the price stated on the transfer deed, transfer completion date, postcode, property type, old/new indicator, tenure indicator and address/geographic fields.

PPD does not provide all information needed to value a property or explain why its price changed. For example, it does not directly provide floor area, number of bedrooms, condition, exact lease length, mortgage rate, buyer income, asking price, full marketing history or a complete set of neighbourhood amenities.

PPD excludes certain transfers and transactions, including transactions not lodged for registration and some transfers not made for value. It is therefore not a census of every change in property ownership.

Official source: https://www.gov.uk/guidance/about-the-price-paid-data

## 9. Why raw average price changes can mislead

Suppose one year has more detached houses sold and another year has more flats sold. The average transaction price can change because the mix of properties sold changed, even if prices for comparable properties did not change.

The UK House Price Index addresses this by using mix adjustment and a hedonic regression approach with additional property attributes. Our project currently compares observed PPD transactions and should describe its median/mean changes as unadjusted transaction-level comparisons, not as a like-for-like house-price index.

Official sources:
- https://www.gov.uk/government/publications/about-the-uk-house-price-index/about-the-uk-house-price-index
- https://www.gov.uk/government/publications/about-the-uk-house-price-index/quality-and-methodology

## 10. How data analytics creates value in real estate

Potential users include:
- Estate agencies: understand local transaction activity and property-type mix.
- Property developers: compare locations and understand where transactions are concentrated.
- Lenders and financial institutions: monitor market activity and geographic exposure (with richer risk data than PPD alone).
- Investors and asset managers: explore market segments and long-term trends (not treat raw PPD as an investment recommendation).
- Local authorities and housing researchers: understand transaction patterns and housing-market geography.
- Market research teams: produce area and segment reports.

Possible analytics questions:
1. Which districts have the highest transaction volumes?
2. How do median prices differ by property type and district?
3. How do Category A transaction counts change month by month?
4. What is the observed price difference between new-build and established transactions?
5. How does freehold/leasehold composition vary by geography and property type?
6. Which locations have low transaction counts, making their median prices volatile?
7. Are extreme prices concentrated in particular property types or PPD categories?

## 11. Important analytical cautions

- Keep Category A and B separate for headline residential KPIs.
- Use medians alongside means because property prices are usually right-skewed.
- Show transaction counts alongside medians, especially for small areas.
- Do not call a raw median change a house-price index or inflation rate.
- Do not infer causation from descriptive correlations.
- Do not automatically delete low or high prices; investigate transaction context.
- Blank SAON/locality fields are not automatically errors.
- Record the dataset download date because PPD files may be updated.
- Review HM Land Registry's current address-data terms before publishing address-level data.

## 12. Project conclusion

The PPD dataset gives us a valuable view of completed, registered property transactions in England and Wales. It allows descriptive and diagnostic analysis of prices, volumes, property types, tenure, new-build status and geography. It does not independently explain all price drivers or provide a full property valuation model.

A Data Analyst turns these records into reliable metrics, comparisons, geographic insights, dashboards and evidence-backed recommendations while making the limitations clear.
