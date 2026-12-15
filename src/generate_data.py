import os
import random
import pandas as pd
from datetime import datetime, timedelta

os.makedirs("data/raw", exist_ok=True)

def create_messy_sales_csv(filename="sales_batch_01.csv", num_rows=1000):
    regions = ["North", "north ", " SOUTH", "East", "West", None]
    categories = ["Electronics", "electronics", "Clothing ", "Home & Kitchen", "Books", None]
    
    records = []
    base_date = datetime(2026, 11, 1)

    for i in range(1, num_rows + 1):
        order_id = f"ORD-{10000 + i}"
        order_date = (base_date + timedelta(days=random.randint(0, 30))).strftime("%Y-%m-%d")
        region = random.choice(regions)
        category = random.choice(categories)
        quantity = random.randint(1, 5)
        unit_price = round(random.uniform(10.0, 500.0), 2)
        discount = random.choice([0.0, 0.05, 0.10, 0.15, None])

        # Intentionally inject ~10% dirty data to test our ETL cleaning rules
        error_roll = random.random()
        if error_roll < 0.02:
            order_id = None                    # Missing primary key
        elif error_roll < 0.04:
            order_date = "2026-99-99"          # Invalid date
        elif error_roll < 0.06:
            quantity = -2                      # Negative quantity
        elif error_roll < 0.08:
            unit_price = 0.0                   # Zero price

        records.append({
            "order_id": order_id,
            "order_date": order_date,
            "store_region": region,
            "product_category": category,
            "quantity": quantity,
            "unit_price": unit_price,
            "discount_pct": discount
        })

    df = pd.DataFrame(records)

    # Intentionally add 25 duplicate rows
    duplicates = df.sample(n=25, random_state=42)
    df = pd.concat([df, duplicates], ignore_index=True)

    output_path = os.path.join("data/raw", filename)
    df.to_csv(output_path, index=False)
    print(f"Generated {len(df)} messy rows at {output_path}")

if __name__ == "__main__":
    create_messy_sales_csv("sales_batch_01.csv", num_rows=1000)