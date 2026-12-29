"""Load HM Land Registry annual PPD files into the MySQL raw staging table.

Run from the repository root:
    python scripts/03_load_staging.py

To intentionally clear and reload staging:
    python scripts/03_load_staging.py --replace
"""

from pathlib import Path
import argparse
import getpass

import pandas as pd
import mysql.connector

ROOT = Path(__file__).resolve().parents[1]

SOURCE_FILES = {
    2024: ROOT / "pp-2024.csv.gz",
    2025: ROOT / "pp-2025.csv.gz",
}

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

BATCH_SIZE = 10_000

INSERT_SQL = """
INSERT INTO stg_ppd_raw (
    transaction_id,
    price,
    date_of_transfer,
    postcode,
    property_type,
    old_new,
    duration,
    paon,
    saon,
    street,
    locality,
    town_city,
    district,
    county,
    ppd_category_type,
    record_status,
    source_year,
    source_file
)
VALUES (
    %s, %s, %s, %s, %s, %s, %s, %s, %s,
    %s, %s, %s, %s, %s, %s, %s, %s, %s
)
"""


def load_file(cursor, connection, year, file_path):
    """Read one compressed file and insert its rows in batches."""

    if not file_path.exists():
        raise FileNotFoundError(f"Source file not found: {file_path}")

    print(f"\nStarting {year}: {file_path.name}")

    total_loaded = 0

    chunks = pd.read_csv(
        file_path,
        compression="gzip",
        header=None,
        names=COLUMNS,
        dtype="string",
        keep_default_na=False,
        chunksize=BATCH_SIZE,
        on_bad_lines="error",
    )

    for batch_number, chunk in enumerate(chunks, start=1):

        if len(chunk.columns) != 16:
            raise ValueError(
                f"Expected 16 columns, found {len(chunk.columns)}"
            )

        rows = [
            tuple(row) + (year, file_path.name)
            for row in chunk.itertuples(index=False, name=None)
        ]

        try:
            cursor.executemany(INSERT_SQL, rows)
            connection.commit()
        except Exception:
            connection.rollback()
            raise

        total_loaded += len(rows)

        print(
            f"{year} | Batch {batch_number} | "
            f"Loaded: {total_loaded:,}"
        )

    print(f"Completed {year}: {total_loaded:,} rows")
    return total_loaded


def main():
    parser = argparse.ArgumentParser(
        description="Load annual PPD files into MySQL staging."
    )

    parser.add_argument(
        "--replace",
        action="store_true",
        help="Clear existing staging rows before loading.",
    )

    args = parser.parse_args()

    print("HM Land Registry PPD - Staging Loader")
    print("-------------------------------------")

    username = input("MySQL username: ")
    password = getpass.getpass("MySQL password: ")

    connection = mysql.connector.connect(
        host="127.0.0.1",
        port=3306,
        user=username,
        password=password,
        database="real_estate_market_intelligence",
    )

    cursor = connection.cursor()

    try:
        cursor.execute("SELECT COUNT(*) FROM stg_ppd_raw")
        existing_rows = cursor.fetchone()[0]

        if existing_rows > 0 and not args.replace:
            raise RuntimeError(
                f"Staging already contains {existing_rows:,} rows. "
                "Use --replace only if you intentionally want "
                "to clear and reload the staging table."
            )

        if args.replace:
            print("Clearing existing staging records...")
            cursor.execute("TRUNCATE TABLE stg_ppd_raw")
            connection.commit()

        grand_total = 0

        for year, file_path in SOURCE_FILES.items():
            loaded = load_file(
                cursor,
                connection,
                year,
                file_path,
            )
            grand_total += loaded

        cursor.execute("""
            SELECT source_year, COUNT(*)
            FROM stg_ppd_raw
            GROUP BY source_year
            ORDER BY source_year
        """)

        print("\nFinal database reconciliation:")
        for year, count in cursor.fetchall():
            print(f"{year}: {count:,} rows")

        cursor.execute("SELECT COUNT(*) FROM stg_ppd_raw")
        database_total = cursor.fetchone()[0]

        print(f"\nTotal loaded by script: {grand_total:,}")
        print(f"Total rows in database: {database_total:,}")

        if grand_total != database_total:
            raise RuntimeError("Final row-count reconciliation failed.")

        print("\nStaging load completed successfully!")

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    main()
