from pathlib import Path
import pandas as pd

RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# 1. Load raw datasets
sales = pd.read_csv(RAW_DIR / "sales.csv")
customers = pd.read_csv(RAW_DIR / "customers.csv")
products = pd.read_csv(RAW_DIR / "products.csv")
sales_reps = pd.read_csv(RAW_DIR / "sales_reps.csv")
regions = pd.read_csv(RAW_DIR / "regions.csv")

# 2. Convert dates
sales["sale_date"] = pd.to_datetime(sales["sale_date"])

customers["join_date"] = pd.to_datetime(
    customers["join_date"]
)

sales_reps["hire_date"] = pd.to_datetime(
    sales_reps["hire_date"]
)

# 3. Join sales with customers
df = sales.merge(
    customers,
    on="customer_id",
    how="left",
    validate="many_to_one",
    indicator=True,
)

unmatched = (df["_merge"] != "both").sum()
if unmatched > 0:
    raise ValueError(
        f"{unmatched} sales records have no matching customer"
    )
df = df.drop(columns=["_merge"])

# 4. Join products
df = df.merge(
    products,
    on="product_id",
    how="left",
    validate="many_to_one",
    indicator=True,
)

unmatched = (df["_merge"] != "both").sum()
if unmatched > 0:
    raise ValueError(
        f"{unmatched} sales records have no matching product"
    )
df = df.drop(columns=["_merge"])

# 5. Join sales representatives
# Rename region_id to avoid column collision
sales_reps = sales_reps.rename(
    columns={"region_id": "rep_region_id"}
)

df = df.merge(
    sales_reps,
    on="rep_id",
    how="left",
    validate="many_to_one",
    indicator=True,
)

unmatched = (df["_merge"] != "both").sum()
if unmatched > 0:
    raise ValueError(
        f"{unmatched} sales records have no matching representative"
    )
df = df.drop(columns=["_merge"])

# 6. Join region information
df = df.merge(
    regions,
    on="region_id",
    how="left",
    validate="many_to_one",
    indicator=True,
)

unmatched = (df["_merge"] != "both").sum()
if unmatched > 0:
    raise ValueError(
        f"{unmatched} sales records have no matching region"
    )
df = df.drop(columns=["_merge"])

# Regional consistency validation
regional_mismatches = (
    df["region_id"] != df["rep_region_id"]
).sum()
if regional_mismatches > 0:
    raise ValueError(
        f"{regional_mismatches} regional mismatches detected"
    )

# 7. Calculate business metrics
df["total_revenue"] = (
    df["quantity"] * df["unit_price"]
).round(2)

df["total_cost"] = (
    df["quantity"] * df["cost"]
).round(2)

df["gross_profit"] = (
    df["total_revenue"] - df["total_cost"]
).round(2)

df["profit_margin_pct"] = (
    df["gross_profit"]
    .div(df["total_revenue"].where(df["total_revenue"] != 0))
    * 100
).round(2)

df["discount_pct"] = (
    (df["price"] - df["unit_price"])
    .div(df["price"].where(df["price"] != 0))
    * 100
).round(2)

# 8. Remove unnecessary columns
df = df.drop(columns=["cost", "price"])

# Ensure record count is preserved
if len(df) != len(sales):
    raise ValueError(
        "Record count changed during transformation"
    )

# 9. Save processed dataset
output_file = PROCESSED_DIR / "sales_enriched.csv"

df.to_csv(output_file, index=False)

# 10. Display summary
print("ETL TRANSFORM COMPLETED")
print("--------------------------------")
print("Raw sales records:", len(sales))
print("Processed records:", len(df))
print("Columns generated:", len(df.columns))
print("Missing values:", df.isnull().sum().sum())
print("Output file:", output_file.resolve())
