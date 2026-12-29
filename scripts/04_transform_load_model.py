"""
Phase 4.2: Chunked staging-to-star-schema loader.

Run with Python 3.9 in the project's py39 environment:
    python scripts/04_transform_load_model.py

The script reads staging rows with an unbuffered cursor and inserts fact rows
in batches. Credentials are prompted at runtime and are never written to disk.
It preserves Category A and B and never changes stg_ppd_raw.
"""

from datetime import datetime
from getpass import getpass
import sys
import time

import mysql.connector
from mysql.connector import Error


DATABASE = "real_estate_market_intelligence"
BATCH_SIZE = 5000
EXPECTED_STAGING_ROWS = 1_937_337

PROPERTY_TYPES = {
    "D": "Detached",
    "S": "Semi-detached",
    "T": "Terraced",
    "F": "Flats/Maisonettes",
    "O": "Other",
}


def connect():
    print("MySQL connection details (password is entered privately).")
    host = input("Host [MZ-Prime-X]: ").strip() or "MZ-Prime-X"
    port_text = input("Port [3306]: ").strip() or "3306"
    user = input("Username [root]: ").strip() or "root"
    password = getpass("MySQL password: ")

    connection_args = {
        "host": host,
        "port": int(port_text),
        "user": user,
        "password": password,
        "database": DATABASE,
        "autocommit": False,
        "connection_timeout": 30,
    }

    # Use separate connections: the staging cursor streams rows while the
    # write connection commits dimension and fact batches.
    read_conn = mysql.connector.connect(**connection_args)
    try:
        write_conn = mysql.connector.connect(**connection_args)
    except Exception:
        read_conn.close()
        raise
    return read_conn, write_conn


def parse_transfer_date(value):
    value = (value or "").strip()
    return datetime.strptime(value, "%Y-%m-%d %H:%M").date()


def load_dimensions(conn):
    cur = conn.cursor()

    # Property type dimension is already seeded by 01_create_schema.sql.
    cur.executemany(
        """
        INSERT INTO dim_property_type (property_type_key, property_type_name)
        VALUES (%s, %s)
        ON DUPLICATE KEY UPDATE property_type_name = VALUES(property_type_name)
        """,
        list(PROPERTY_TYPES.items()),
    )

    # Distinct transfer dates are small compared with the transaction table.
    cur.execute(
        """
        SELECT DISTINCT TRIM(date_of_transfer)
        FROM stg_ppd_raw
        WHERE date_of_transfer IS NOT NULL AND TRIM(date_of_transfer) <> ''
        """
    )
    date_values = [row[0] for row in cur.fetchall()]
    date_rows = []
    for raw_date in date_values:
        d = parse_transfer_date(raw_date)
        date_rows.append((
            int(d.strftime("%Y%m%d")),
            d,
            d.year,
            (d.month - 1) // 3 + 1,
            d.month,
            d.strftime("%B"),
            d.strftime("%Y-%m"),
        ))

    cur.executemany(
        """
        INSERT INTO dim_date
            (date_key, full_date, calendar_year, quarter_number,
             month_number, month_name, `year_month`)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            full_date = VALUES(full_date),
            calendar_year = VALUES(calendar_year),
            quarter_number = VALUES(quarter_number),
            month_number = VALUES(month_number),
            month_name = VALUES(month_name),
            `year_month` = VALUES(`year_month`)
        """,
        date_rows,
    )

    # Normalize district/county labels while preserving missing district as
    # an explicit "Not stated" member for reconciliation.
    cur.execute(
        """
        SELECT DISTINCT
            COALESCE(NULLIF(UPPER(TRIM(district)), ''), 'Not stated') AS district_name,
            COALESCE(NULLIF(UPPER(TRIM(county)), ''), '') AS county_name
        FROM stg_ppd_raw
        """
    )
    district_rows = cur.fetchall()
    cur.executemany(
        """
        INSERT INTO dim_district (district_name, county_name)
        VALUES (%s, %s)
        ON DUPLICATE KEY UPDATE district_name = VALUES(district_name)
        """,
        district_rows,
    )
    conn.commit()
    cur.close()

    # Build compact lookup maps for the streaming fact load.
    cur = conn.cursor()
    cur.execute("SELECT date_key, full_date FROM dim_date")
    date_map = {row[1]: row[0] for row in cur.fetchall()}

    cur.execute("SELECT district_key, district_name, county_name FROM dim_district")
    district_map = {(row[1], row[2]): row[0] for row in cur.fetchall()}
    cur.close()

    print("Dimension preparation complete:")
    print("  Dates:", len(date_map))
    print("  District/county combinations:", len(district_map))
    print("  Property types:", len(PROPERTY_TYPES))
    return date_map, district_map


def load_fact(read_conn, write_conn, date_map, district_map):
    read_cur = read_conn.cursor(buffered=False)
    write_cur = write_conn.cursor()

    read_cur.execute(
        """
        SELECT transaction_id, price, date_of_transfer, property_type,
               old_new, duration, ppd_category_type, record_status,
               source_year, district, county
        FROM stg_ppd_raw
        ORDER BY staging_row_id
        """
    )

    insert_sql = """
        INSERT IGNORE INTO fact_property_transactions
            (transaction_id, price_gbp, transfer_date_key, district_key,
             property_type_key, old_new, duration, ppd_category_type,
             record_status, source_year)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """

    batch = []
    read_count = 0
    attempted_count = 0
    started = time.time()

    for row in read_cur:
        read_count += 1
        (
            transaction_id, price, raw_date, property_type,
            old_new, duration, category, record_status,
            source_year, district, county
        ) = row

        transaction_id = (transaction_id or "").strip()
        property_type = (property_type or "").strip().upper()
        old_new = (old_new or "").strip().upper()
        duration = (duration or "").strip().upper()
        category = (category or "").strip().upper()
        record_status = (record_status or "").strip().upper()

        if not transaction_id:
            raise ValueError("Blank transaction_id encountered in staging.")
        if not str(price).strip().isdigit() or int(price) <= 0:
            raise ValueError("Invalid/non-positive price for " + transaction_id)
        if property_type not in PROPERTY_TYPES:
            raise ValueError("Unknown property type for " + transaction_id)
        if old_new not in ("Y", "N") or duration not in ("F", "L"):
            raise ValueError("Invalid old_new/duration for " + transaction_id)
        if category not in ("A", "B") or record_status not in ("A", "C", "D"):
            raise ValueError("Invalid category/status for " + transaction_id)

        transfer_date = parse_transfer_date(raw_date)
        date_key = date_map.get(transfer_date)
        if date_key is None:
            raise ValueError("Date dimension lookup failed for " + transaction_id)

        district_name = (district or "").strip().upper() or "Not stated"
        county_name = (county or "").strip().upper()
        district_key = district_map.get((district_name, county_name))
        if district_key is None:
            raise ValueError("District dimension lookup failed for " + transaction_id)

        batch.append((
            transaction_id,
            int(price),
            date_key,
            district_key,
            property_type,
            old_new,
            duration,
            category,
            record_status,
            int(source_year),
        ))

        if len(batch) >= BATCH_SIZE:
            write_cur.executemany(insert_sql, batch)
            write_conn.commit()
            attempted_count += len(batch)
            batch.clear()
            if attempted_count % 50000 == 0:
                elapsed = max(time.time() - started, 1)
                print(
                    "Processed {:,} fact rows | {:,.0f} rows/sec".format(
                        attempted_count, attempted_count / elapsed
                    )
                )

    if batch:
        write_cur.executemany(insert_sql, batch)
        write_conn.commit()
        attempted_count += len(batch)
        batch.clear()

    read_cur.close()
    write_cur.close()
    elapsed = max(time.time() - started, 1)
    print("Staging rows read: {:,}".format(read_count))
    print("Fact rows attempted: {:,}".format(attempted_count))
    print("Fact load elapsed: {:.1f} seconds".format(elapsed))


def print_reconciliation(conn):
    cur = conn.cursor()
    cur.execute(
        """
        SELECT
            (SELECT COUNT(*) FROM stg_ppd_raw),
            (SELECT COUNT(*) FROM fact_property_transactions),
            (SELECT COUNT(*) FROM dim_date),
            (SELECT COUNT(*) FROM dim_district),
            (SELECT COUNT(*) FROM dim_property_type)
        """
    )
    staging, fact, dates, districts, types = cur.fetchone()

    print("\nFinal reconciliation")
    print("--------------------")
    print("Staging rows:       {:,}".format(staging))
    print("Fact rows:          {:,}".format(fact))
    print("Date dimension:     {:,}".format(dates))
    print("District dimension: {:,}".format(districts))
    print("Property types:     {:,}".format(types))

    cur.execute(
        """
        SELECT source_year, ppd_category_type, COUNT(*)
        FROM fact_property_transactions
        GROUP BY source_year, ppd_category_type
        ORDER BY source_year, ppd_category_type
        """
    )
    print("\nYear/category reconciliation")
    for year, category, count in cur.fetchall():
        print("{} | {} | {:,}".format(year, category, count))

    cur.close()

    if staging != EXPECTED_STAGING_ROWS:
        print("\nWARNING: staging count differs from the expected audited count.")
    if fact != staging:
        print("\nWARNING: fact and staging counts differ. Investigate before analysis.")
    else:
        print("\nSUCCESS: staging and fact row counts match.")


def main():
    read_conn = None
    write_conn = None
    try:
        read_conn, write_conn = connect()
        print("\nConnected to MySQL.")
        date_map, district_map = load_dimensions(write_conn)
        load_fact(read_conn, write_conn, date_map, district_map)
        print_reconciliation(write_conn)
    except (Error, ValueError, KeyError) as exc:
        if write_conn is not None and write_conn.is_connected():
            write_conn.rollback()
        print("\nETL stopped:", exc)
        print("Any already committed batches remain in the fact table.")
        print("The script uses INSERT IGNORE, so rerunning it resumes safely.")
        sys.exit(1)
    finally:
        for conn in (read_conn, write_conn):
            if conn is not None and conn.is_connected():
                conn.close()


if __name__ == "__main__":
    main()
