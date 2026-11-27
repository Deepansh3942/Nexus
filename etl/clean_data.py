from pathlib import Path
import pandas as pd

# Configuration
INPUT_FILE = Path("data/processed/sales_enriched.csv")
OUTPUT_FILE = Path("data/processed/sales_cleaned.csv")
REPORT_FILE = Path("data/processed/cleaning_report.txt")

# Load enriched data
df = pd.read_csv(INPUT_FILE)

initial_rows = len(df)
changes = []

print("\n========== DATA CLEANING ==========\n")

# 1. Normalize text columns
text_columns = df.select_dtypes(
    include=["object", "string"]
).columns

for column in text_columns:
    original = df[column].copy()

    df[column] = df[column].map(
        lambda value: value.strip()
        if isinstance(value, str)
        else value
    )

    changed = sum(
        isinstance(value, str)
        and value != value.strip()
        for value in original
    )

    if changed:
        changes.append(
            f"{column}: {changed} values trimmed"
        )

print("1. Text normalization completed")


# 2. Standardize dates
date_columns = [
    "sale_date",
    "join_date",
    "hire_date",
]

for column in date_columns:
    original = df[column].copy()

    df[column] = pd.to_datetime(
        df[column],
        errors="coerce"
    )

    newly_invalid = (
        original.notna() & df[column].isna()
    ).sum()

    if newly_invalid > 0:
        changes.append(
            f"{column}: {newly_invalid} invalid dates"
        )

print("2. Date standardization completed")


# 3. Numeric type enforcement
numeric_columns = [
    "quantity",
    "unit_price",
    "total_revenue",
    "total_cost",
    "gross_profit",
    "profit_margin_pct",
    "discount_pct",
]

for column in numeric_columns:
    original = df[column].copy()

    df[column] = pd.to_numeric(
        df[column],
        errors="coerce"
    )

    newly_invalid = (
        original.notna() & df[column].isna()
    ).sum()

    if newly_invalid > 0:
        changes.append(
            f"{column}: {newly_invalid} invalid numeric values"
        )

print("3. Numeric standardization completed")


# 4. Identify duplicate transactions
duplicate_count = df["sale_id"].duplicated().sum()

print("4. Duplicate transactions:", duplicate_count)

if duplicate_count > 0:
    df = df.drop_duplicates(
        subset=["sale_id"],
        keep="first"
    )
    changes.append(
        f"{duplicate_count} duplicate transactions removed"
    )


# 5. Missing value validation
missing_count = df.isnull().sum().sum()

print("5. Missing values:", missing_count)


# 6. Business rule validation
invalid_quantity = (df["quantity"] <= 0).sum()
invalid_price = (df["unit_price"] <= 0).sum()
invalid_discount = (
    (df["discount_pct"] < 0)
    | (df["discount_pct"] > 15)
).sum()

invalid_dates = df[
    ["sale_date", "join_date", "hire_date"]
].isnull().sum().sum()

print("6. Invalid quantities:", invalid_quantity)
print("Invalid prices:", invalid_price)
print("Invalid discounts:", invalid_discount)
print("Invalid dates:", invalid_dates)


# 7. Save cleaned data
df.to_csv(
    OUTPUT_FILE,
    index=False,
    date_format="%Y-%m-%d"
)

# 8. Generate cleaning report
report = [
    "========== CLEANING REPORT ==========",
    f"Initial records: {initial_rows}",
    f"Final records: {len(df)}",
    f"Records removed: {initial_rows - len(df)}",
    f"Duplicate transactions found: {duplicate_count}",
    f"Missing values: {df.isnull().sum().sum()}",
    f"Invalid quantities: {invalid_quantity}",
    f"Invalid prices: {invalid_price}",
    f"Invalid discounts: {invalid_discount}",
    f"Invalid dates: {invalid_dates}",
    "",
    "CHANGES MADE:",
    *(changes if changes else ["No corrections required"]),
]

REPORT_FILE.write_text(
    "\n".join(report),
    encoding="utf-8"
)

print("\n========== CLEANING COMPLETED ==========")
print("Initial records:", initial_rows)
print("Final records:", len(df))
print("Records removed:", initial_rows - len(df))
print("Output:", OUTPUT_FILE)
print("Report:", REPORT_FILE)
