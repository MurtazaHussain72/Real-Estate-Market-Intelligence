-- Phase 4.1: MySQL 8+ analytical schema
-- Run in MySQL Workbench. Review database naming before execution.

CREATE DATABASE IF NOT EXISTS real_estate_market_intelligence;
USE real_estate_market_intelligence;

-- 1. Staging table: preserve source values as text.
CREATE TABLE IF NOT EXISTS stg_ppd_raw (
    staging_row_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    source_year SMALLINT NOT NULL,
    source_file VARCHAR(100) NOT NULL,
    transaction_id VARCHAR(64),
    price VARCHAR(32),
    date_of_transfer VARCHAR(32),
    postcode VARCHAR(32),
    property_type VARCHAR(8),
    old_new VARCHAR(8),
    duration VARCHAR(8),
    paon VARCHAR(255),
    saon VARCHAR(255),
    street VARCHAR(255),
    locality VARCHAR(255),
    town_city VARCHAR(255),
    district VARCHAR(255),
    county VARCHAR(255),
    ppd_category_type VARCHAR(8),
    record_status VARCHAR(8),
    loaded_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (staging_row_id),
    INDEX idx_stg_year_category (source_year, ppd_category_type),
    INDEX idx_stg_transaction_id (transaction_id)
) ENGINE=InnoDB;

-- 2. Date dimension.
CREATE TABLE IF NOT EXISTS dim_date (
    date_key INT NOT NULL,
    full_date DATE NOT NULL,
    calendar_year SMALLINT NOT NULL,
    quarter_number TINYINT NOT NULL,
    month_number TINYINT NOT NULL,
    month_name VARCHAR(12) NOT NULL,
    `year_month` CHAR(7) NOT NULL,
    PRIMARY KEY (date_key),
    UNIQUE KEY uq_dim_date_full_date (full_date)
) ENGINE=InnoDB;

-- 3. District dimension. County is retained to disambiguate district names.
CREATE TABLE IF NOT EXISTS dim_district (
    district_key INT UNSIGNED NOT NULL AUTO_INCREMENT,
    district_name VARCHAR(255) NOT NULL,
    county_name VARCHAR(255) NOT NULL DEFAULT '',
    PRIMARY KEY (district_key),
    UNIQUE KEY uq_dim_district_county (district_name, county_name)
) ENGINE=InnoDB;

-- 4. Property type dimension.
CREATE TABLE IF NOT EXISTS dim_property_type (
    property_type_key CHAR(1) NOT NULL,
    property_type_name VARCHAR(50) NOT NULL,
    PRIMARY KEY (property_type_key)
) ENGINE=InnoDB;

INSERT INTO dim_property_type (property_type_key, property_type_name)
VALUES
    ('D', 'Detached'),
    ('S', 'Semi-detached'),
    ('T', 'Terraced'),
    ('F', 'Flats/Maisonettes'),
    ('O', 'Other')
ON DUPLICATE KEY UPDATE
    property_type_name = VALUES(property_type_name);

-- 5. Transaction fact table. One row per unique source transaction.
-- Category A and B remain separately identifiable in ppd_category_type.
CREATE TABLE IF NOT EXISTS fact_property_transactions (
    transaction_id VARCHAR(64) NOT NULL,
    price_gbp BIGINT UNSIGNED NOT NULL,
    transfer_date_key INT NOT NULL,
    district_key INT UNSIGNED NULL,
    property_type_key CHAR(1) NOT NULL,
    old_new CHAR(1) NOT NULL,
    duration CHAR(1) NOT NULL,
    ppd_category_type CHAR(1) NOT NULL,
    record_status CHAR(1) NOT NULL,
    source_year SMALLINT NOT NULL,
    PRIMARY KEY (transaction_id),
    CONSTRAINT fk_fact_date
        FOREIGN KEY (transfer_date_key) REFERENCES dim_date(date_key),
    CONSTRAINT fk_fact_district
        FOREIGN KEY (district_key) REFERENCES dim_district(district_key),
    CONSTRAINT fk_fact_property_type
        FOREIGN KEY (property_type_key) REFERENCES dim_property_type(property_type_key),
    CONSTRAINT chk_fact_price_positive CHECK (price_gbp > 0),
    CONSTRAINT chk_fact_old_new CHECK (old_new IN ('Y', 'N')),
    CONSTRAINT chk_fact_duration CHECK (duration IN ('F', 'L')),
    CONSTRAINT chk_fact_category CHECK (ppd_category_type IN ('A', 'B')),
    CONSTRAINT chk_fact_record_status CHECK (record_status IN ('A', 'C', 'D')),
    INDEX idx_fact_category_date (ppd_category_type, transfer_date_key),
    INDEX idx_fact_district_category (district_key, ppd_category_type),
    INDEX idx_fact_type_category (property_type_key, ppd_category_type),
    INDEX idx_fact_year_category (source_year, ppd_category_type)
) ENGINE=InnoDB;

-- Intentionally not included here:
-- INSERT ... SELECT population logic. It will be added only after
-- staging validation and row-reconciliation rules are implemented.
