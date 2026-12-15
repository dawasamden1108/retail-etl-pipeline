CREATE DATABASE IF NOT EXISTS retail_etl;
USE retail_etl;

-- 1. Main table for clean sales data
CREATE TABLE IF NOT EXISTS fact_sales (
    order_id VARCHAR(20) PRIMARY KEY,
    order_date DATE NOT NULL,
    store_region VARCHAR(50) NOT NULL,
    product_category VARCHAR(50) NOT NULL,
    quantity INT NOT NULL,
    unit_price DECIMAL(10, 2) NOT NULL,
    discount_pct DECIMAL(4, 2) DEFAULT 0.00,
    gross_revenue DECIMAL(12, 2) NOT NULL,
    net_revenue DECIMAL(12, 2) NOT NULL,
    loaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Audit log table to track every pipeline run
CREATE TABLE IF NOT EXISTS etl_audit_log (
    run_id INT AUTO_INCREMENT PRIMARY KEY,
    file_name VARCHAR(255),
    run_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    rows_extracted INT,
    rows_loaded INT,
    rows_rejected INT,
    status VARCHAR(20),
    error_message TEXT
);