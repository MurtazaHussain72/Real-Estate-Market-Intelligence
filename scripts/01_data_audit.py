"""Reproducible first-pass audit for HM Land Registry annual PPD files.

Run from the repository root:
    python scripts/01_data_audit.py

Dependencies:
    pandas

The script looks for the compressed source files in data/raw/ first, then
falls back to the repository root (the current project layout).
"""

from pathlib import Path
import hashlib
import json

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR_CANDIDATES = [ROOT / "data" / "raw", ROOT]

COLUMNS = [
    "transaction_id",
    "price",
    "date_of_transfer",
    "postcode",
    "property_type",
    "old_new",
    "duration",
    "paon",
    "saon",
    "street",
    "locality",
    "town_city",
    "district",
    "county",
    "ppd_category_type",
    "record_status",
]


def find_data_file(year: int) -> Path:
    filename = f"pp-{year}.csv.gz"
    for directory in DATA_DIR_CANDIDATES:
        candidate = directory / filename
        if candidate.exists():
            return candidate
    searched = ", ".join(str(path / filename) for path in DATA_DIR_CANDIDATES)
    raise FileNotFoundError(f"Could not find {filename}. Searched: {searched}")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def audit_file(path: Path, year: int) -> dict:
    df = pd.read_csv(
        path,
        compression="gzip",
        header=None,
        names=COLUMNS,
        dtype="string",
        keep_default_na=False,
    )

    blank_counts = {
        column: int(df[column].str.strip().eq("").sum())
        for column in COLUMNS
    }
    prices = pd.to_numeric(df["price"], errors="coerce")
    dates = pd.to_datetime(df["date_of_transfer"], errors="coerce")

    return {
        "file": path.name,
        "year": year,
        "rows": int(len(df)),
        "columns": int(df.shape[1]),
        "sha256": sha256_file(path),
        "date_min": None if dates.isna().all() else str(dates.min().date()),
        "date_max": None if dates.isna().all() else str(dates.max().date()),
        "invalid_dates": int(dates.isna().sum()),
        "dates_outside_expected_year": int(dates.dt.year.ne(year).sum()),
        "duplicate_transaction_ids": int(df["transaction_id"].duplicated().sum()),
        "exact_duplicate_rows": int(df.duplicated().sum()),
        "blank_counts": blank_counts,
        "distinct_nonblank_postcodes": int(
            df.loc[df["postcode"].str.strip().ne(""), "postcode"].nunique()
        ),
        "distinct_districts": int(df["district"].nunique()),
        "distinct_counties": int(df["county"].nunique()),
        "distinct_towns_cities": int(df["town_city"].nunique()),
        "price_profile": {
            "min": float(prices.min()),
            "q25": float(prices.quantile(0.25)),
            "median": float(prices.median()),
            "mean": float(prices.mean()),
            "q75": float(prices.quantile(0.75)),
            "q95": float(prices.quantile(0.95)),
            "q99": float(prices.quantile(0.99)),
            "max": float(prices.max()),
            "below_1000": int(prices.lt(1000).sum()),
            "non_positive": int(prices.le(0).sum()),
            "non_numeric": int(prices.isna().sum()),
        },
        "categorical_distributions": {
            column: {
                str(key): int(value)
                for key, value in df[column].value_counts(dropna=False).items()
            }
            for column in [
                "property_type",
                "old_new",
                "duration",
                "ppd_category_type",
                "record_status",
            ]
        },
    }


def main() -> None:
    results = [
        audit_file(find_data_file(year), year)
        for year in (2024, 2025)
    ]

    output_dir = ROOT / "reports"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "data_audit_results.json"
    output_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(json.dumps(results, indent=2))
    print(f"\nSaved audit output to: {output_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
