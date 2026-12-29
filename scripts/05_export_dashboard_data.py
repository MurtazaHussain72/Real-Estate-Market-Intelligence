"""Export validated MySQL analytical views to a static JSON file for GitHub Pages.

Run from the repository root:
    python scripts/05_export_dashboard_data.py

The script reads existing Phase 4.3 views only. It does not alter source,
staging, dimension, or fact tables. Category A remains the primary population;
Category B is exported separately.
"""
from datetime import date, datetime
from decimal import Decimal
import json
import os
from pathlib import Path
import getpass

import mysql.connector

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "dashboard-data.json"
DATABASE = "real_estate_market_intelligence"

VIEWS = {
    "annual": "SELECT * FROM v_category_a_year_summary ORDER BY calendar_year",
    "headline_all": """SELECT ROUND(AVG(CASE WHEN row_num IN (FLOOR((record_count + 1) / 2), FLOOR((record_count + 2) / 2)) THEN price_gbp END), 2) AS median_price_gbp FROM (SELECT price_gbp, ROW_NUMBER() OVER (ORDER BY price_gbp, transaction_id) AS row_num, COUNT(*) OVER () AS record_count FROM v_category_a_transactions) AS ranked""",
    "monthly": "SELECT * FROM v_category_a_monthly_activity ORDER BY month_start",
    "property_type": "SELECT * FROM v_category_a_property_type_year ORDER BY calendar_year, property_type_key",
    "district_year": "SELECT * FROM v_category_a_district_year ORDER BY calendar_year, district_name",
    "district_ranking": "SELECT * FROM v_category_a_district_price_ranking ORDER BY calendar_year, median_price_gbp DESC",
    "district_change": "SELECT * FROM v_category_a_district_activity_change ORDER BY district_name",
    "new_build": "SELECT * FROM v_category_a_new_build_summary ORDER BY calendar_year, property_type_key, old_new",
    "tenure": "SELECT * FROM v_category_a_tenure_summary ORDER BY calendar_year, property_type_key, duration",
    "category_b": "SELECT * FROM v_category_b_year_property_type ORDER BY calendar_year, property_type_key",
    "category_comparison": "SELECT * FROM v_ppd_category_year_comparison ORDER BY calendar_year",
}

def clean(value):
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    if isinstance(value, Decimal):
        return float(value)
    return value

def main():
    print("Connect to the local MySQL database. Password input is hidden.")
    password = os.getenv("MYSQL_PASSWORD") or getpass.getpass("MySQL password: ")
    connection = mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "localhost"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        user=os.getenv("MYSQL_USER", "root"),
        password=password,
        database=DATABASE,
    )
    try:
        payload = {
            "metadata": {
                "project": "Residential Property Market Intelligence",
                "source": "HM Land Registry Price Paid Data",
                "period": "2024-2025",
                "primary_population": "Category A (Standard PPD)",
                "secondary_population": "Category B (Additional PPD), separate exploratory analysis",
                "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
                "currency": "GBP",
                "district_ranking_minimum_transactions": 100,
            }
        }
        cursor = connection.cursor(dictionary=True)
        for key, query in VIEWS.items():
            print("Exporting", key, "...")
            cursor.execute(query)
            payload[key] = [
                {column: clean(value) for column, value in row.items()}
                for row in cursor.fetchall()
            ]
            print("  rows:", len(payload[key]))
        cursor.close()
        OUTPUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        print("\nDashboard data exported:", OUTPUT)
        print("File size: {:,.0f} KB".format(OUTPUT.stat().st_size / 1024))
        print("Review the JSON and confirm it contains no address-level or personal data before publishing.")
    finally:
        connection.close()

if __name__ == "__main__":
    main()
