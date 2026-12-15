import os
import glob
import shutil
import pandas as pd

from urllib.parse import quote_plus
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

# ==========================================
# 1. CONNECT TO MYSQL DATABASE
# ==========================================
load_dotenv()  # Reads your DB_USER, DB_PASS, DB_HOST, DB_NAME from the .env file

db_user = os.getenv("DB_USER")
db_pass = quote_plus(os.getenv("DB_PASS"))  # Safely encodes '@' and other special characters
db_host = os.getenv("DB_HOST")
db_name = os.getenv("DB_NAME")

# Create the connection link between Python and MySQL
connection_url = f"mysql+pymysql://{db_user}:{db_pass}@{db_host}/{db_name}"
engine = create_engine(connection_url)


# ==========================================
# 2. MAIN ETL PROCESS
# ==========================================
# Find all CSV files waiting inside data/raw/
csv_files = glob.glob("data/raw/*.csv")

if len(csv_files) == 0:
    print("No new CSV files found in data/raw/.")

for file_path in csv_files:
    file_name = os.path.basename(file_path)
    print(f"Starting ETL for: {file_name}")

    try:
        # --- STEP A: EXTRACT (Read the raw CSV) ---
        df = pd.read_csv(file_path)
        total_raw_rows = len(df)

        # --- STEP B: TRANSFORM (Clean the messy data) ---
        # 1. Remove rows with no order_id, and remove duplicate order_ids
        df = df.dropna(subset=["order_id"])
        df = df.drop_duplicates(subset=["order_id"])

        # 2. Fix messy text (fill blanks, trim spaces, fix capitalization)
        df["store_region"] = df["store_region"].fillna("UNKNOWN").str.strip().str.upper()
        df["product_category"] = df["product_category"].fillna("General").str.strip().str.title()

        # 3. Fix dates (turn bad dates like '2026-99-99' into empty/NaT and remove them)
        df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
        df = df.dropna(subset=["order_date"])

        # 4. Keep only valid sales (quantity and price must be greater than 0)
        df = df[df["quantity"] > 0]
        df = df[df["unit_price"] > 0]

        # 5. Calculate revenue columns
        df["discount_pct"] = df["discount_pct"].fillna(0.0)
        df["gross_revenue"] = (df["quantity"] * df["unit_price"]).round(2)
        df["net_revenue"] = (df["gross_revenue"] * (1 - df["discount_pct"])).round(2)

        # --- STEP C: LOAD (Save clean data into MySQL) ---
        # Check which order_ids are ALREADY in MySQL so we never insert duplicates
        existing_orders = pd.read_sql("SELECT order_id FROM fact_sales", engine)
        df = df[~df["order_id"].isin(existing_orders["order_id"])]

        # Insert the clean rows into the 'fact_sales' table
        df.to_sql("fact_sales", con=engine, if_exists="append", index=False)

        loaded_rows = len(df)
        rejected_rows = total_raw_rows - loaded_rows

        # --- STEP D: LOG & ARCHIVE ---
        # Record a summary row in 'etl_audit_log'
        audit_sql = text("""
            INSERT INTO etl_audit_log 
            (file_name, rows_extracted, rows_loaded, rows_rejected, status)
            VALUES (:fname, :raw, :loaded, :rejected, 'SUCCESS')
        """)
        with engine.begin() as conn:
            conn.execute(audit_sql, {
                "fname": file_name,
                "raw": total_raw_rows,
                "loaded": loaded_rows,
                "rejected": rejected_rows
            })

        # Move the finished CSV file from data/raw/ to data/processed/
        shutil.move(file_path, f"data/processed/{file_name}")
        print(f"Done! Loaded {loaded_rows} clean rows. Rejected {rejected_rows} bad rows.")

    except Exception as error:
        print(f"Error processing {file_name}: {error}")