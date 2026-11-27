from pathlib import Path
import sys
import pandas as pd

DATA_DIR = Path("data/raw")


def main():
    # Load datasets
    regions = pd.read_csv(DATA_DIR / "regions.csv")
    customers = pd.read_csv(DATA_DIR / "customers.csv")
    products = pd.read_csv(DATA_DIR / "products.csv")
    sales_reps = pd.read_csv(DATA_DIR / "sales_reps.csv")
    sales = pd.read_csv(DATA_DIR / "sales.csv")

    datasets = {
        "regions": regions,
        "customers": customers,
        "products": products,
        "sales_reps": sales_reps,
        "sales": sales,
    }

    overall_passed = True

    print("\n========== DATA QUALITY REPORT ==========\n")

    # 1. Row counts
    print("1. ROW COUNTS")

    for name, df in datasets.items():
        print(f"{name}: {len(df)} rows")


    # 2. Missing values
    print("\n2. MISSING VALUES")

    for name, df in datasets.items():
        missing = df.isnull().sum().sum()
        print(f"{name}: {missing} missing values")

        if missing > 0:
            overall_passed = False


    # 3. Duplicate primary keys
    print("\n3. DUPLICATE IDs")

    primary_keys = {
        "regions": ("region_id", regions),
        "customers": ("customer_id", customers),
        "products": ("product_id", products),
        "sales_reps": ("rep_id", sales_reps),
        "sales": ("sale_id", sales),
    }

    for name, (column, df) in primary_keys.items():
        duplicates = df[column].duplicated().sum()
        print(f"{name}: {duplicates} duplicate IDs")

        if duplicates > 0:
            overall_passed = False

        missing_ids = df[column].isnull().sum()
        print(f"{name}: {missing_ids} missing IDs")

        if missing_ids > 0:
            overall_passed = False


    # 4. Foreign key validation
    print("\n4. FOREIGN KEY VALIDATION")

    checks = {
        "sales.customer_id": (
            sales["customer_id"], customers["customer_id"]
        ),
        "sales.product_id": (
            sales["product_id"], products["product_id"]
        ),
        "sales.rep_id": (
            sales["rep_id"], sales_reps["rep_id"]
        ),
        "customers.region_id": (
            customers["region_id"], regions["region_id"]
        ),
        "sales_reps.region_id": (
            sales_reps["region_id"], regions["region_id"]
        ),
    }

    for name, (source, reference) in checks.items():
        invalid = (~source.isin(reference)).sum()
        print(f"{name}: {invalid} invalid references")

        if invalid > 0:
            overall_passed = False


    # 5. Regional consistency
    print("\n5. REGIONAL CONSISTENCY")

    merged = sales.merge(
        customers,
        on="customer_id",
        validate="many_to_one"
    )

    merged = merged.merge(
        sales_reps,
        on="rep_id",
        suffixes=("_customer", "_rep"),
        validate="many_to_one"
    )

    mismatches = (
        merged["region_id_customer"] != merged["region_id_rep"]
    ).sum()

    print("Regional mismatches:", mismatches)

    if mismatches > 0:
        overall_passed = False


    # 6. Numeric validation
    print("\n6. NUMERIC VALIDATION")

    invalid_quantities = (sales["quantity"] <= 0).sum()
    invalid_costs = (products["cost"] <= 0).sum()
    invalid_prices = (products["price"] <= 0).sum()
    invalid_sale_prices = (sales["unit_price"] <= 0).sum()

    print("Invalid quantities:", invalid_quantities)
    print("Invalid product costs:", invalid_costs)
    print("Invalid product prices:", invalid_prices)
    print("Invalid sale prices:", invalid_sale_prices)

    if any([
        invalid_quantities > 0,
        invalid_costs > 0,
        invalid_prices > 0,
        invalid_sale_prices > 0
    ]):
        overall_passed = False


    # 7. Date validation
    print("\n7. DATE VALIDATION")

    for name, df, column in [
        ("customers", customers, "join_date"),
        ("sales_reps", sales_reps, "hire_date"),
        ("sales", sales, "sale_date"),
    ]:
        invalid_dates = pd.to_datetime(
            df[column], errors="coerce"
        ).isna().sum()

        print(f"{name}: {invalid_dates} invalid dates")

        if invalid_dates > 0:
            overall_passed = False


    print("\n========== VALIDATION COMPLETED ==========")

    if overall_passed:
        print("Overall result: PASSED")
        sys.exit(0)
    else:
        print("Overall result: FAILED")
        sys.exit(1)


if __name__ == "__main__":
    main()
