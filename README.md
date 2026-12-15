# Automated Retail ETL Pipeline (Python + MySQL)

An end-to-end, idempotent ETL (Extract, Transform, Load) pipeline built with **Python** and **MySQL**. It automates the ingestion of messy daily retail sales CSV files, enforces data quality and validation rules, loads clean records into a relational database, and logs execution metrics for full pipeline observability.

---

## 📌 Business Problem & Impact
Retail branches generate daily sales CSVs that frequently contain human and system errors—duplicate orders, missing keys, negative quantities, zero prices, and inconsistent text formatting. Loading raw data directly into reporting tables corrupts financial KPIs.

**This pipeline solves that by:**
* **Eliminating Manual Cleanup:** Replaces repetitive spreadsheet fixes with an automated Python transformation script.
* **Ensuring Data Integrity:** Rejects corrupted records before database insertion and standardizes categorical fields (`store_region`, `product_category`).
* **Guaranteeing Idempotency:** Validates incoming `order_id` primary keys against existing database records and archives processed files so re-runs never double-count revenue.
* **Providing Auditability:** Tracks every run in `etl_audit_log` with exact counts of extracted, loaded, and rejected rows.

---

## 🏗️ Architecture

```text
[Raw CSVs: data/raw/]
       │
       ▼  (Extract & Transform: Python + Pandas)
[Data Quality Engine: Deduplication, Null Handling, Date & Price Validation]
       │
       ▼  (Idempotent Load: SQLAlchemy + PyMySQL)
[MySQL Database (retail_etl): fact_sales & etl_audit_log]
       │
       ▼  (Archive & Analytics)
[Processed Archive: data/processed/]  +  [Analytical SQL Queries: sql/02_analytics.sql]
```

---

## 📂 Project Structure

```text
retail-etl-pipeline/
├── data/
│   ├── raw/                        # Landing zone for incoming raw CSV files (gitignored)
│   └── processed/                  # Archive for successfully processed CSVs (gitignored)
├── images/                         # Pipeline execution, schema, and SQL query screenshots
├── sql/
│   ├── 01_schema.sql               # DDL script for retail_etl database, fact_sales & etl_audit_log
│   └── 02_analytics.sql            # Business intelligence queries (CTEs & Window Functions)
├── src/
│   ├── generate_data.py            # Generates synthetic retail CSVs with intentional dirty data
│   └── etl_pipeline.py             # Main automated Extract-Transform-Load & logging script
├── .env.example                    # Template for MySQL environment variables
├── .gitignore                      # Excludes .env, Python cache, and local CSV data
├── requirements.txt                # Python package dependencies
└── README.md                       # Project documentation
```

---

## 🗄️ Database Schema (EER Diagram)

The `retail_etl` database consists of two tables:
* **`fact_sales`**: Stores validated, deduplicated order-level transactions with calculated `gross_revenue` and `net_revenue`.
* **`etl_audit_log`**: Records metadata and row-level reconciliation counts for every batch execution.

![Database Schema Diagram](images/schema_diagram.png)

---

## ✅ Pipeline Verification & Data Quality Proof

Running `etl_pipeline.py` against a 1,025-row messy batch (`sales_batch_01.csv`) successfully cleaned and loaded **928 valid rows** while catching and rejecting **97 corrupted/duplicate rows**.

### ETL Audit Log (`etl_audit_log`)
<!-- Save your audit log screenshot as images/audit_log_proof.png -->
![ETL Audit Log Proof](images/audit_log_proof.png)

---

## 📊 Analytical SQL & Business Insights (`sql/02_analytics.sql`)

To demonstrate SQL reporting capabilities on top of the cleaned warehouse table, `sql/02_analytics.sql` answers three core retail questions using **CTEs** and **Window Functions**:

### 1. Revenue & Order Performance by Region
Aggregates total orders, units sold, gross/net revenue, and average order value (AOV) across store regions.
<!-- Save your Query 1 screenshot as images/query_1_regional_revenue.png -->
![Query 1 - Regional Revenue Summary](images/query_1_regional_revenue.png)

### 2. Top-Performing Product Category per Region (`RANK()` Window Function)
Uses a Common Table Expression (CTE) and `RANK() OVER (PARTITION BY store_region ...)` to identify the highest-grossing category in each territory.
<!-- Save your Query 2 screenshot as images/query_2_top_category.png -->
![Query 2 - Top Category per Region](images/query_2_top_category.png)

### 3. Daily Revenue & 7-Day Rolling Average (`ROWS BETWEEN` Window Frame)
Smooths daily sales volatility by calculating a moving 7-day average alongside daily net revenue.
<!-- Save your Query 3 screenshot as images/query_3_rolling_avg.png -->
![Query 3 - 7-Day Rolling Average](images/query_3_rolling_avg.png)

---

## 🚀 How to Run Locally

### 1. Clone the Repository & Install Dependencies
```bash
git clone https://github.com/dawasamden1108/retail-etl-pipeline.git
cd retail-etl-pipeline
pip install -r requirements.txt
```

### 2. Initialize the MySQL Database
1. Open **MySQL Workbench 8.0 CE** and connect to your local server.
2. Open and execute `sql/01_schema.sql` to create the `retail_etl` database, `fact_sales` table, and `etl_audit_log` table.

### 3. Configure Environment Variables
1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```
2. Update `.env` with your MySQL credentials:
   ```text
   DB_USER=retail_etl_user
   DB_PASS=your_password_here
   DB_HOST=localhost
   DB_NAME=retail_etl
   ```

### 4. Generate Messy Test Data & Run the ETL Pipeline
```bash
# Step 1: Generate 1,025 sample rows with intentional nulls, duplicates, and bad dates
python src/generate_data.py

# Step 2: Execute the ETL pipeline
python src/etl_pipeline.py
```

### 5. Run Analytical Queries
Open `sql/02_analytics.sql` in MySQL Workbench and execute the queries to view regional performance, category rankings, and rolling revenue trends.

---

## 🛠️ Tech Stack
* **Language:** Python 3 (Pandas, SQLAlchemy, PyMySQL, python-dotenv)
* **Database:** MySQL 8.0 & MySQL Workbench 8.0 CE
* **Version Control:** Git & GitHub