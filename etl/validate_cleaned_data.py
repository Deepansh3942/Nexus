
from pathlib import Path
import sys
import pandas as pd
import numpy as np

# ==========================================
# 1. CONFIGURATION
# ==========================================

FILE_PATH = Path("data/processed/sales_cleaned.csv")
TRANSFORMED_FILE = Path("data/processed/sales_enriched.csv")

# ==========================================
# 2. LOAD DATA
# ==========================================

df = pd.read_csv(FILE_PATH)
transformed_df = pd.read_csv(TRANSFORMED_FILE)

print("\n========== CLEANED DATA VALIDATION ==========\n")

# ==========================================
# 3. REQUIRED COLUMNS
# ==========================================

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
    "join_date",
    "status",
    "category",
    "rep_region_id",
    "hire_date",
    "region_name",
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

print("1. REQUIRED COLUMNS")
print("Missing columns:", missing_columns)

if missing_columns:
    print("\nValidation cannot continue.")
    sys.exit(1)

# ==========================================
# 4. DATASET STRUCTURE
# ==========================================

print("\n2. DATASET STRUCTURE")

print("Total rows:", len(df))
print("Total columns:", len(df.columns))

# ==========================================
# 5. RECORD COUNT
# ==========================================

print("\n3. RECORD COUNT")

record_count_valid = len(df) == len(transformed_df)

print("Record count preserved:", record_count_valid)

# ==========================================
# 6. DUPLICATE CHECK
# ==========================================

print("\n4. DUPLICATE CHECK")

duplicate_count = df["sale_id"].duplicated().sum()

print("Duplicate sale IDs:", duplicate_count)

# ==========================================
# 7. MISSING VALUES
# ==========================================

print("\n5. MISSING VALUES")

missing_count = df.isnull().sum().sum()

print("Total missing values:", missing_count)

# ==========================================
# 8. DATE VALIDATION
# ==========================================

print("\n6. DATE VALIDATION")

date_columns = [
    "sale_date",
    "join_date",
    "hire_date",
]

date_valid = True

for column in date_columns:
    parsed_dates = pd.to_datetime(
        df[column],
        errors="coerce"
    )

    invalid_count = parsed_dates.isna().sum()

    print(f"{column}: {invalid_count} invalid dates")

    if invalid_count > 0:
        date_valid = False

# ==========================================
# 9. NUMERIC VALIDATION
# ==========================================

print("\n7. NUMERIC VALIDATION")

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

# ==========================================
# 10. BUSINESS RULES
# ==========================================

print("\n8. BUSINESS RULE VALIDATION")

invalid_quantity = (df["quantity"] <= 0).sum()

invalid_price = (df["unit_price"] <= 0).sum()

invalid_discount = (
    (df["discount_pct"] < 0)
    | (df["discount_pct"] > 15)
).sum()

print("Invalid quantities:", invalid_quantity)
print("Invalid prices:", invalid_price)
print("Invalid discounts:", invalid_discount)

# ==========================================
# 11. FINANCIAL VALIDATION
# ==========================================

print("\n9. FINANCIAL VALIDATION")

revenue_valid = np.isclose(
    df["total_revenue"],
    df["quantity"] * df["unit_price"],
    atol=0.01
).all()

cost_valid = np.isclose(
    df["total_cost"],
    transformed_df["total_cost"],
    atol=0.01
).all()

profit_valid = np.isclose(
    df["gross_profit"],
    df["total_revenue"] - df["total_cost"],
    atol=0.01
).all()

expected_margin = (
    df["gross_profit"]
    .div(df["total_revenue"].where(
        df["total_revenue"] != 0
    ))
    * 100
)

margin_valid = np.isclose(
    df["profit_margin_pct"],
    expected_margin,
    atol=0.01
).all()

print("Revenue calculations:", revenue_valid)
print("Cost calculations:", cost_valid)
print("Profit calculations:", profit_valid)
print("Profit margin calculations:", margin_valid)

# ==========================================
# 12. FOREIGN KEY VALIDATION
# ==========================================

print("\n10. FOREIGN KEY VALIDATION")

customers = pd.read_csv("data/raw/customers.csv")
products = pd.read_csv("data/raw/products.csv")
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

# ==========================================
# 13. FINAL VALIDATION
# ==========================================

checks = {
    "Required columns": len(missing_columns) == 0,
    "Dataset structure": len(df.columns) == 20,
    "Record count": record_count_valid,
    "No duplicate IDs": duplicate_count == 0,
    "No missing values": missing_count == 0,
    "Date validity": date_valid,
    "Numeric validity": numeric_valid,
    "Quantity validity": invalid_quantity == 0,
    "Price validity": invalid_price == 0,
    "Discount validity": invalid_discount == 0,
    "Revenue calculations": revenue_valid,
    "Cost calculations": cost_valid,
    "Profit calculations": profit_valid,
    "Margin calculations": margin_valid,
}

checks.update(foreign_key_checks)

print("\n========== FINAL VALIDATION ==========\n")

for name, passed in checks.items():
    print(f"{name}: {'PASS' if passed else 'FAIL'}")

overall_passed = all(checks.values())

print("\nOverall result:",
      "PASSED" if overall_passed else "FAILED")

sys.exit(0 if overall_passed else 1)
