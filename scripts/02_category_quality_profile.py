"""Category A/B technical validation for HM Land Registry PPD.
Run from repository root: python scripts/02_category_quality_profile.py
Requires pandas. Writes JSON and Markdown reports under reports/.
Price thresholds are review flags, never automatic deletion rules.
"""
from pathlib import Path
import hashlib
import json
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SEARCH_DIRS = [ROOT / "data" / "raw", ROOT]
YEARS = (2024, 2025)
COLUMNS = [
    "transaction_id", "price", "date_of_transfer", "postcode",
    "property_type", "old_new", "duration", "paon", "saon", "street",
    "locality", "town_city", "district", "county", "ppd_category_type",
    "record_status",
]
CODES = {
    "property_type": {"D", "S", "T", "F", "O"},
    "old_new": {"Y", "N"}, "duration": {"F", "L"},
    "ppd_category_type": {"A", "B"}, "record_status": {"A", "C", "D"},
}
ADDRESS_FIELDS = ["postcode", "saon", "street", "locality"]


def source_file(year):
    name = f"pp-{year}.csv.gz"
    for folder in SEARCH_DIRS:
        candidate = folder / name
        if candidate.exists():
            return candidate
    raise FileNotFoundError(f"{name} not found in {SEARCH_DIRS}")


def file_hash(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def profile(df, year, category):
    d = df.loc[df.ppd_category_type.eq(category)].copy()
    price = pd.to_numeric(d.price, errors="coerce")
    dates = pd.to_datetime(d.date_of_transfer, errors="coerce")
    q = price.quantile([.25, .5, .75, .9, .95, .99, .999])
    missing = {}
    for col in ADDRESS_FIELDS:
        n = int(d[col].str.strip().eq("").sum())
        missing[col] = {"count": n, "percent": round(n / len(d) * 100, 4)}
    distributions = {
        col: {str(k): int(v) for k, v in d[col].value_counts().items()}
        for col in ["property_type", "old_new", "duration", "record_status"]
    }
    unexpected = {
        col: sorted(set(d[col].unique()) - allowed)
        for col, allowed in CODES.items()
    }
    low = d.loc[price.lt(1000)]
    high = d.loc[price.gt(5_000_000)]
    top = d.assign(_price=price).nlargest(5, "_price")
    top_rows = [{
        "price_gbp": int(r.price), "date": r.date_of_transfer,
        "property_type": r.property_type, "town_city": r.town_city,
        "district": r.district, "county": r.county,
    } for r in top.itertuples()]
    return {
        "year": year, "category": category, "records": int(len(d)),
        "share_percent": round(len(d) / len(df) * 100, 3),
        "date_min": str(dates.min().date()), "date_max": str(dates.max().date()),
        "invalid_dates": int(dates.isna().sum()),
        "dates_outside_year": int(dates.dt.year.ne(year).sum()),
        "invalid_prices": int(price.isna().sum()),
        "non_positive_prices": int(price.le(0).sum()),
        "price_gbp": {
            "min": float(price.min()), "q25": float(q.loc[.25]),
            "median": float(q.loc[.5]), "mean": round(float(price.mean()), 2),
            "q75": float(q.loc[.75]), "q90": float(q.loc[.9]),
            "q95": float(q.loc[.95]), "q99": float(q.loc[.99]),
            "q999": float(q.loc[.999]), "max": float(price.max()),
        },
        "screening": {
            "below_1000": int(price.lt(1000).sum()),
            "below_10000": int(price.lt(10000).sum()),
            "above_1m": int(price.gt(1_000_000).sum()),
            "above_5m": int(price.gt(5_000_000).sum()),
            "above_10m": int(price.gt(10_000_000).sum()),
            "below_1000_by_type": {str(k): int(v) for k, v in low.property_type.value_counts().items()},
            "above_5m_by_type": {str(k): int(v) for k, v in high.property_type.value_counts().items()},
        },
        "missing_address_fields": missing,
        "categorical_distributions": distributions,
        "unexpected_codes": unexpected,
        "category_a_type_o_count": int(d.property_type.eq("O").sum()) if category == "A" else None,
        "top_5_high_value": top_rows,
    }


def main():
    results, source_meta = [], []
    for year in YEARS:
        path = source_file(year)
        df = pd.read_csv(path, compression="gzip", header=None, names=COLUMNS,
                         dtype="string", keep_default_na=False)
        source_meta.append({"year": year, "file": path.name,
                            "rows": len(df), "sha256": file_hash(path)})
        for category in ("A", "B"):
            results.append(profile(df, year, category))
        print(f"{year}: {len(df):,} rows | SHA256 {file_hash(path)}")

    out = ROOT / "reports"
    out.mkdir(exist_ok=True)
    payload = {"source_files": source_meta, "profiles": results}
    (out / "category_quality_profile.json").write_text(
        json.dumps(payload, indent=2), encoding="utf-8")

    lines = [
        "# Category-wise Data Quality Profile", "",
        "Category A is the primary residential-analysis population. Category B is",
        "kept separate for exploratory analysis. Thresholds (£1,000, £5m, £10m)",
        "are investigation flags, not automatic exclusions.", "",
        "## Price and volume summary", "",
        "| Year | Category | Records | Share | Median | Mean | Min | Max |",
        "|---:|:---:|---:|---:|---:|---:|---:|---:|",
    ]
    for x in results:
        p = x["price_gbp"]
        lines.append(f"| {x['year']} | {x['category']} | {x['records']:,} | "
                     f"{x['share_percent']:.3f}% | £{p['median']:,.0f} | "
                     f"£{p['mean']:,.0f} | £{p['min']:,.0f} | £{p['max']:,.0f} |")
    lines += ["", "## Price screening", "",
              "| Year | Category | Below £1,000 | Above £5m | Above £10m |",
              "|---:|:---:|---:|---:|---:|"]
    for x in results:
        s = x["screening"]
        lines.append(f"| {x['year']} | {x['category']} | {s['below_1000']:,} | "
                     f"{s['above_5m']:,} | {s['above_10m']:,} |")
    lines += ["", "## Missing address fields", "",
              "| Year | Category | Postcode | SAON | Street | Locality |",
              "|---:|:---:|---:|---:|---:|---:|"]
    for x in results:
        m = x["missing_address_fields"]
        cells = [f"{m[c]['count']:,} ({m[c]['percent']:.3f}%)" for c in ADDRESS_FIELDS]
        lines.append(f"| {x['year']} | {x['category']} | " + " | ".join(cells) + " |")
    lines += ["", "## Code, date and price validation", ""]
    for x in results:
        lines += [
            f"### {x['year']} Category {x['category']}", "",
            f"- Property types: {x['categorical_distributions']['property_type']}",
            f"- Old/new: {x['categorical_distributions']['old_new']}",
            f"- Tenure: {x['categorical_distributions']['duration']}",
            f"- Record status: {x['categorical_distributions']['record_status']}",
            f"- Unexpected codes: {x['unexpected_codes']}",
            f"- Category A type O count: {x['category_a_type_o_count']}",
            f"- Dates: {x['date_min']} to {x['date_max']}; invalid {x['invalid_dates']}; outside year {x['dates_outside_year']}.",
            f"- Prices: invalid {x['invalid_prices']}; zero/negative {x['non_positive_prices']}.", "",
        ]
    lines += ["## Highest-value records for review", "",
              "Only broad geography is included; transaction IDs and granular addresses are omitted.", ""]
    for x in results:
        lines += [f"### {x['year']} Category {x['category']}", "",
                  "| Price | Date | Type | Town/city | District |",
                  "|---:|---|:---:|---|---|"]
        for r in x["top_5_high_value"]:
            lines.append(f"| £{r['price_gbp']:,} | {r['date']} | {r['property_type']} | "
                         f"{r['town_city']} | {r['district']} |")
        lines.append("")
    lines += [
        "## Initial decisions", "",
        "1. Keep A and B separate in analytical tables, measures and dashboard KPIs.",
        "2. Category A contains D/S/T/F only in these extracts; no Category A type O records were observed.",
        "3. Category B is not synonymous with type O; it contains D/S/T/F as well as O.",
        "4. SAON and locality blanks are frequent; do not impute them by default.",
        "5. Review low and high prices in context. Do not delete records solely due to thresholds.",
        "6. No invalid dates, out-of-year dates, invalid numeric prices, non-positive prices,",
        "   or unexpected category/property/old-new/duration/status codes were observed.",
        "",
        "## Limitations", "",
        "This profile cannot establish whether a transaction is an arm's-length market sale,",
        "whether consideration covers multiple assets, or whether an extreme value is erroneous.",
        "It is a structural and distributional validation, not a legal review.", "",
    ]
    (out / "category_quality_profile.md").write_text("\n".join(lines), encoding="utf-8")
    print("Wrote reports/category_quality_profile.json and .md")


if __name__ == "__main__":
    main()
