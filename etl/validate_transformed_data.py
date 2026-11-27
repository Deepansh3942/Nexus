from pathlib import Path
import sys
import pandas as pd
import numpy as np

# Configuration
FILE_PATH = Path("data/processed/sales_enriched.csv")

# Load transformed dataset
df = pd.read_csv(FILE_PATH)

print("\n========== TRANSFORMED DATA VALIDATION ==========\n")

# 1. Required columns
print("1. REQUIRED COLUMNS")

required_columns = [
    "sale_id",
    "customer_id",
    "product_id",
    "rep_id",
    "sale_date",
    "quantity",
    "unit_price",
    "segment",
    "region_id",
    "rep_region_id",
    "region_name",
    "category",
    "total_revenue",
    "total_cost",
    "gross_profit",
    "profit_margin_pct",
    "discount_pct",
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

print("Missing required columns:", missing_columns)

if missing_columns:
    print("Validation cannot continue.")
    print("Missing required columns:", missing_columns)
    sys.exit(1)


# 2. Basic structure
print("\n2. DATASET STRUCTURE")

print("Total rows:", len(df))
print("Total columns:", len(df.columns))
print("Duplicate sale IDs:", df["sale_id"].duplicated().sum())


# 3. Missing values
print("\n3. MISSING VALUES")

print("Total missing values:", df.isnull().sum().sum())


# 4. Record-count validation
print("\n4. RECORD COUNT VALIDATION")

raw_sales = pd.read_csv("data/raw/sales.csv")

record_count_valid = len(df) == len(raw_sales)

print(
    "Record count matches raw sales:",
    record_count_valid
)


# 5. Revenue validation
print("\n5. REVENUE VALIDATION")

expected_revenue = (
    df["quantity"] * df["unit_price"]
).round(2)

revenue_errors = ~np.isclose(
    df["total_revenue"],
    expected_revenue,
    atol=0.01
)

print("Incorrect revenue calculations:", revenue_errors.sum())


# 6. Cost validation
print("\n6. COST VALIDATION")

# Reconstruct expected cost from the raw product data
products = pd.read_csv("data/raw/products.csv")

cost_lookup = products.set_index("product_id")["cost"]

expected_cost = (
    df["product_id"].map(cost_lookup) * df["quantity"]
).round(2)

cost_errors = ~np.isclose(
    df["total_cost"],
    expected_cost,
    atol=0.01
)

print("Incorrect cost calculations:", cost_errors.sum())


# 7. Profit validation
print("\n7. PROFIT VALIDATION")

expected_profit = (
    df["total_revenue"] - df["total_cost"]
).round(2)

profit_errors = ~np.isclose(
    df["gross_profit"],
    expected_profit,
    atol=0.01
)

print("Incorrect profit calculations:", profit_errors.sum())


# 8. Profit margin validation
print("\n8. PROFIT MARGIN VALIDATION")

expected_margin = (
    df["gross_profit"]
    .div(df["total_revenue"].where(df["total_revenue"] != 0))
    * 100
).round(2)

margin_errors = ~np.isclose(
    df["profit_margin_pct"],
    expected_margin,
    atol=0.01
)

print("Incorrect margin calculations:", margin_errors.sum())


# 9. Discount validation
print("\n9. DISCOUNT VALIDATION")

price_lookup = products.set_index("product_id")["price"]

expected_discount = (
    (
        df["product_id"].map(price_lookup)
        - df["unit_price"]
    )
    .div(
        df["product_id"].map(price_lookup).where(
            df["product_id"].map(price_lookup) != 0
        )
    )
    * 100
).round(2)

discount_errors = ~np.isclose(
    df["discount_pct"],
    expected_discount,
    atol=0.01
)

print("Incorrect discount calculations:", discount_errors.sum())

print(
    "Discounts outside expected range:",
    (
        (df["discount_pct"] < 0)
        | (df["discount_pct"] > 15)
    ).sum()
)


# 10. Regional consistency
print("\n10. REGIONAL CONSISTENCY")

regional_errors = (
    df["region_id"] != df["rep_region_id"]
).sum()

print("Regional mismatches:", regional_errors)


# 11. Foreign-key validation
print("\n11. FOREIGN KEY VALIDATION")

customers = pd.read_csv("data/raw/customers.csv")
sales_reps = pd.read_csv("data/raw/sales_reps.csv")
regions = pd.read_csv("data/raw/regions.csv")

foreign_key_checks = {
    "Customer references": df["customer_id"].isin(
        customers["customer_id"]
    ).all(),

    "Product references": df["product_id"].isin(
        products["product_id"]
    ).all(),

    "Sales rep references": df["rep_id"].isin(
        sales_reps["rep_id"]
    ).all(),

    "Region references": df["region_id"].isin(
        regions["region_id"]
    ).all(),
}

for name, passed in foreign_key_checks.items():
    print(f"{name}: {'PASS' if passed else 'FAIL'}")


# 12. Numeric validity
print("\n12. NUMERIC VALIDITY")

numeric_columns = [
    "quantity",
    "unit_price",
    "total_revenue",
    "total_cost",
    "gross_profit",
    "profit_margin_pct",
    "discount_pct",
]

numeric_valid = np.isfinite(
    df[numeric_columns].to_numpy(dtype=float)
).all()

print("Numeric values are finite:", numeric_valid)


# 13. Final result
checks = {
    "Required columns": len(missing_columns) == 0,
    "No duplicate sale IDs": not df["sale_id"].duplicated().any(),
    "No missing values": not df.isnull().any().any(),
    "Record count": record_count_valid,
    "Revenue calculations": not revenue_errors.any(),
    "Cost calculations": not cost_errors.any(),
    "Profit calculations": not profit_errors.any(),
    "Margin calculations": not margin_errors.any(),
    "Discount calculations": not discount_errors.any(),
    "Discount range": (
        (df["discount_pct"] >= 0)
        & (df["discount_pct"] <= 15)
    ).all(),
    "Regional consistency": regional_errors == 0,
    "Numeric values": numeric_valid,
}

checks.update(foreign_key_checks)

print("\n========== FINAL VALIDATION ==========\n")

for name, passed in checks.items():
    print(f"{name}: {'PASS' if passed else 'FAIL'}")

overall_passed = all(checks.values())

print("\nOverall result:",
      "PASSED" if overall_passed else "FAILED")

sys.exit(0 if overall_passed else 1)
