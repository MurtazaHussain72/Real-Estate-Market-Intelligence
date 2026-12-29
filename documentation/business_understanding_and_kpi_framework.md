# Phase 3: Business Understanding and KPI Design

## 1. Initiative summary

**Project:** Residential Property Market Intelligence: Using Generative AI for Real Estate Data Analysis, Business Insights and Interactive Visualization.

**Business objective:** Analyse completed residential property transactions across England and Wales, identify price and transaction-activity differences across locations and property segments, and provide evidence-based insights that support real-estate market understanding and business planning.

**Approved population:**
- Category A (Standard PPD): primary population for residential-market KPIs and headline dashboard metrics.
- Category B (Additional PPD): separate exploratory population; never silently combine with Category A headline metrics.

**Period:** Calendar years 2024 and 2025.

**Analytical nature:** Descriptive and diagnostic analytics. The current project does not claim to forecast prices, estimate causal effects, or produce property valuations.

## 2. Stakeholders and decisions

| Stakeholder | Information need | Potential decision supported |
|---|---|---|
| Estate agents | Local transaction activity, property mix and observed prices | Focus local market research and sales coverage |
| Property developers | Location-level activity and property-type composition | Identify areas for further feasibility research |
| Property investors / asset managers | Segment and geographic transaction patterns | Shortlist areas or segments for deeper due diligence |
| Mortgage and lending teams | Transaction and price distribution by geography/segment | Monitor market exposure; PPD alone is not a credit-risk model |
| Market researchers | Monthly/yearly changes and segment comparisons | Prepare market monitoring reports |
| Local authorities / housing researchers | Local transaction patterns and housing mix | Inform further housing-market research |

These are potential stakeholder uses, not claims that PPD alone is sufficient for each decision.

## 3. Business problem statements

### BP1. Limited visibility of local price differences
A national average hides substantial variation between districts and property types. Analyse median transaction prices by district, property type and year to identify where observed prices differ.

### BP2. Unclear transaction activity patterns
Businesses need to understand where and when recorded transactions are concentrated. Analyse monthly transaction counts and district-level volumes.

### BP3. Property-type composition changes
Changes in the mix of detached, semi-detached, terraced and flat transactions can affect the overall median and mean. Analyse property-type counts, shares and segment-specific prices.

### BP4. New-build and established transaction differences
The market may have different transaction mixes and observed prices for new-build and established properties. Compare transaction counts, shares and median prices within comparable property segments.

### BP5. Tenure composition is not visible in headline price metrics
Freehold and leasehold transactions may have different geographic and property-type compositions. Analyse tenure shares and observed prices, while acknowledging that PPD does not include lease length, ground rent or service charges.

### BP6. Unusual price records can distort summary metrics
Very low or high recorded prices can materially affect means and charts. Identify extreme observations, examine their category and property-type context, and document review rules. Do not automatically delete records based only on a threshold.

## 4. Business questions

1. How many Category A transactions were recorded in 2024 and 2025?
2. How did monthly Category A transaction volumes vary across the two years?
3. What are the overall mean and median transaction prices by year?
4. How do median prices differ across D, S, T and F property types?
5. Which districts have the highest and lowest transaction counts?
6. Which districts have the highest median prices, subject to a minimum transaction-count rule?
7. How do transaction counts and median prices vary by property type and district?
8. What share of Category A transactions are new-build versus established?
9. How do observed new-build and established prices compare by property type?
10. What share of Category A transactions are freehold versus leasehold?
11. How do tenure composition and observed prices vary by property type and district?
12. How has the geographic distribution of transaction activity changed from 2024 to 2025?
13. Which records fall into low-price and high-price review bands, and what property/category patterns do they show?
14. How do Category B transaction patterns differ from Category A when analysed separately?

## 5. KPI framework

### Primary KPIs

| KPI | Definition / calculation | Why it matters | Source fields |
|---|---|---|---|
| Category A transaction count | Count of records where category = A | Measures recorded transaction activity in the dataset | transaction_id, ppd_category_type |
| Median transaction price | Median of price for Category A transactions | Represents the midpoint of observed transaction prices and is less sensitive to extreme values than the mean | price, ppd_category_type |
| Monthly transaction count | Count of Category A transactions grouped by transfer month | Shows the timing and seasonality of recorded activity | date_of_transfer, ppd_category_type |

These are descriptive market-monitoring KPIs. Transaction count is not the same as total housing demand, and median transaction price is not a like-for-like house-price index.

### Diagnostic / driver metrics

| Metric | Calculation | Diagnostic purpose |
|---|---|---|
| Mean transaction price | Average Category A price | Compare with median to understand influence of high-value tail |
| Median price by property type | Median price grouped by D/S/T/F | Compare observed segment price levels |
| Transaction share by property type | Segment count / total Category A count | Track composition of recorded sales |
| District transaction count | Category A count grouped by district | Identify transaction concentration |
| District median price | Category A median grouped by district | Compare local observed prices |
| New-build transaction share | Category A Y count / Category A total count | Track new-build composition |
| Freehold transaction share | Category A F count / Category A total count | Track tenure composition |
| Median price by old/new and property type | Median price grouped by old_new and property_type | Compare new and established transactions within property segments |
| Median price by tenure and property type | Median price grouped by duration and property_type | Compare observed tenure segments |

### Guardrails and interpretation checks

| Guardrail | Why it is needed |
|---|---|
| Transaction count alongside every district median | Small samples can produce unstable medians |
| Show median and mean together where relevant | Extreme values can pull the mean |
| Category A/B separation | Prevents unlike transaction populations from contaminating headline KPIs |
| Property-type mix alongside overall price changes | Mix changes can move aggregate prices without like-for-like price changes |
| Low/high price review flags | Prevents automatic removal of legitimate or unusual transactions |
| Missing postcode / optional address field monitoring | Makes geographic coverage limitations visible |

## 6. KPI calculation conventions

1. Default headline measures filter to ppd_category_type = A.
2. Category B metrics must be clearly labelled and displayed separately.
3. Use transfer date to derive calendar year and month.
4. Use median as the primary price summary; include mean as a supporting measure.
5. For district rankings, define and disclose a minimum transaction count before ranking medians. A proposed starting threshold is 100 transactions per district per year; test sensitivity before final dashboard publication.
6. Exclude invalid/non-positive prices only if validation identifies them. The current audit found none in these extracts.
7. Do not remove high or low positive prices without documented case-level review.
8. Report prices in GBP.
9. Year-on-year comparisons are raw transaction-level comparisons and can be affected by property, tenure and geographic mix.
10. Do not infer demand, affordability, investment returns or causal price drivers from PPD alone.

## 7. Proposed dashboard structure

### Page 1: Market Overview
- KPI cards: Category A transaction count, median price, mean price, monthly transaction count trend.
- Monthly transaction volume line chart.
- Transaction count and median price by property type.
- New-build / established and freehold / leasehold composition.

### Page 2: Geographic Market Analysis
- District-level transaction count.
- District-level median price with transaction-count context.
- Top/bottom district comparisons using the minimum sample threshold.
- Property-type comparison by district.
- Optional map at district level if geographic boundaries and licensing are appropriate.

### Page 3: Segment and Data Quality Analysis
- Property type, old/new and tenure segmentation.
- Low/high price screening distribution.
- Category B exploratory panel, clearly separated from Category A.
- Data-quality notes and analytical limitations.

## 8. Data requirements and limitations

Available PPD fields include price, transfer date, postcode, property type, old/new flag, tenure, address fields, town/city, district, county and PPD category.

Not available directly in PPD: floor area, bedroom count, condition, exact lease length, service charges, asking price, buyer income, mortgage terms, full listing history and comprehensive neighbourhood attributes.

Potential future enrichment sources could include EPC data, population and labour-market statistics, transport accessibility, local amenities and official housing statistics. Any enrichment requires matching methodology, licensing checks and documentation.

## 9. Success criteria for this analytics project

The project will be considered analytically complete when:
- Each business question maps to a reproducible query or calculation.
- KPI definitions are documented and consistent across SQL and dashboard.
- Category A and B are separated correctly.
- Price distributions and geographic rankings include sample-size context.
- Every chart has a clear business interpretation and limitations.
- Data cleaning and exclusion decisions are reproducible and documented.
- Dashboard numbers reconcile to validated source extracts.

## 10. Decisions to carry into implementation

- Primary analysis population: Category A.
- Category B: separate exploratory analysis.
- Main price statistic: median, with mean as a supporting measure.
- Main activity metric: transaction count, not a proxy labelled as demand.
- Geographic comparison grain: district for initial analysis.
- Proposed minimum district sample for price rankings: 100 transactions per district-year, subject to sensitivity testing.
- No predictive modelling in the current project scope.

## 11. Finalized business requirements (approved)

### BR-01. Audience and purpose
The dashboard's primary audience is general real-estate market research. It should explain observed transaction activity and price patterns clearly to a broad audience, without assuming specialist lending, valuation or investment workflows.

### BR-02. Geographic grain
District is the primary geographic comparison level. Town/city may be used as supporting detail only where useful, but it is not a primary dashboard ranking level.

### BR-03. Analytical population
All headline KPIs and primary dashboard visuals use Category A by default. Category B is shown only in a clearly labelled separate exploratory section/page and must not be included in Category A totals.

### BR-04. Time period and date grain
The initial comparison covers calendar years 2024 and 2025. Monthly trends use the transfer completion date and calendar month. Do not use registration date or publication date as a substitute.

### BR-05. Price measures
Median transaction price is the primary price measure. Mean transaction price is supporting context. All prices are reported in GBP. Raw year-on-year changes must be labelled as transaction-level comparisons, not a like-for-like house-price index.

### BR-06. Geographic ranking reliability
District median-price rankings include only district-year groups with at least 100 Category A transactions. Show transaction count alongside the median. The 100-record threshold is a project presentation rule, not an official statistical standard; test its sensitivity before publication.

### BR-07. Missing geography
Blank or unavailable district values must be retained in a clearly labelled "Not stated" group for reconciliation, but excluded from named-district rankings. Do not silently discard these records.

### BR-08. Outlier handling
Low/high price thresholds are screening flags only. Do not remove positive-price records automatically. Any exclusion must have a documented rule, reason, record count and before/after reconciliation.

### BR-09. Scope of conclusions
The dashboard describes registered transaction records. It must not claim to measure all housing demand, affordability, property value, investment returns or causal drivers without additional data.

## 12. Final KPI dictionary

| KPI ID | KPI | Exact definition | Grain / breakdown | Guardrail |
|---|---|---|---|---|
| KPI-01 | Category A transactions | Count of unique transaction_id where ppd_category_type = A | Year; monthly; district; property type | Reconcile to source category counts |
| KPI-02 | Median transaction price | Median price where ppd_category_type = A | Year; month where useful; district; property type | Show transaction count; do not label as HPI |
| KPI-03 | Monthly transactions | Count of unique transaction_id where category = A, grouped by calendar month of date_of_transfer | Month and year | Use transfer date; retain full calendar sequence |
| KPI-04 | Mean transaction price | Arithmetic mean of price where category = A | Year and selected segments | Supporting metric; sensitive to high values |
| KPI-05 | Property-type transaction share | Count for a property type / total Category A transactions in same filter context | Year; D/S/T/F | Shares should sum to 100% when all valid types included |
| KPI-06 | New-build share | Category A transactions with old_new = Y / all Category A transactions | Year; district; property type | Show counts as well as percentages |
| KPI-07 | Freehold share | Category A transactions with duration = F / all Category A transactions | Year; district; property type | Show counts as well as percentages |
| KPI-08 | District transaction count | Count of unique Category A transaction_id by district | District and year | Include Not stated separately; exclude it from named rankings |
| KPI-09 | District median price | Median Category A price by district and year | District and year | Rank only groups with at least 100 transactions; show count |
| KPI-10 | Median by segment | Median Category A price by old_new, duration and/or property_type | Segment and year | Avoid comparing segments without sample context |

### KPI formula notes

- Transaction count: COUNT(DISTINCT transaction_id), with Category A filter.
- Median: MEDIAN(price) under Category A filter and current visual/filter context.
- Mean: AVERAGE(price) under Category A filter and current visual/filter context.
- Share: numerator count divided by denominator count in the same year and filter context. For property-type share, denominator is all Category A transactions in that context; for new-build and freehold share, denominator is all Category A transactions in that context.
- District price eligibility: district-year transaction count >= 100.
- Month: derive a month-start date from date_of_transfer to support correct chronological sorting.

No performance targets are set at this stage because the project is a descriptive market-analysis exercise, not an operating team with controllable performance levers. We will report observed values and comparisons rather than invent targets.

## 13. Final dashboard requirements

### Page 1: Market Overview
- Headline cards: Category A transaction count, median price, mean price.
- Monthly transaction-count trend.
- Property-type transaction mix and median price.
- New-build and tenure composition.

### Page 2: District Analysis
- District transaction count.
- District median price with transaction count.
- Eligible top/bottom district comparisons (minimum 100 transactions per district-year).
- Year selector and property-type filter.
- "Not stated" geography shown for reconciliation but not ranked as a district.

### Page 3: Segments and Data Quality
- New-build/established, freehold/leasehold and property-type comparisons.
- Low/high price review bands and category/type context.
- Separate Category B exploratory results.
- Clear notes on dataset coverage, missingness and interpretation limits.
