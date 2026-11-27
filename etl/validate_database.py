
from pathlib import Path
import sys

import numpy as np
import pandas as pd

from sqlalchemy import create_engine, inspect, text


# ==========================================
# 1. CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

CSV_FILE = BASE_DIR / "data" / "processed" / "sales_cleaned.csv"

DATABASE_URL = "postgresql+psycopg:///nexus"

TABLE_NAME = "sales_analytics"

engine = create_engine(DATABASE_URL)

EXPECTED_COLUMNS = [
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

NUMERIC_COLUMNS = [
    "quantity",
    "unit_price",
    "total_revenue",
    "total_cost",
    "gross_profit",
    "profit_margin_pct",
    "discount_pct",
]

DATE_COLUMNS = [
    "sale_date",
    "join_date",
    "hire_date",
]

STRING_COLUMNS = [
    col for col in EXPECTED_COLUMNS
    if col not in NUMERIC_COLUMNS + DATE_COLUMNS
]


# ==========================================
# 2. VALIDATION HELPERS
# ==========================================

checks = {}


def report(name, passed, detail=""):

    checks[name] = bool(passed)

    status = "PASS" if passed else "FAIL"

    print(f"{name}: {status}")

    if detail:
        print(f"  {detail}")


def close_enough(actual, expected):

    actual = np.asarray(actual, dtype=float)
    expected = np.asarray(expected, dtype=float)

    return np.isclose(
        actual,
        expected,
        atol=0.01,
        rtol=0,
        equal_nan=False
    ).all()


# ==========================================
# 3. MAIN VALIDATION
# ==========================================

def main():

    print("\n========== NEXUS DATABASE VALIDATION ==========\n")

    try:

        # --------------------------------------
        # Load expected CSV
        # --------------------------------------

        expected_df = pd.read_csv(CSV_FILE)

        # --------------------------------------
        # Connect to PostgreSQL
        # --------------------------------------

        with engine.connect() as connection:

            connection.execute(text("SELECT 1"))

            print("Database connection: SUCCESS")

            # ----------------------------------
            # 1. SCHEMA VALIDATION
            # ----------------------------------

            print("\n1. SCHEMA VALIDATION")

            inspector = inspect(connection)

            actual_columns = [
                column["name"]
                for column in inspector.get_columns(TABLE_NAME)
            ]

            missing_csv_columns = [
                col for col in EXPECTED_COLUMNS
                if col not in expected_df.columns
            ]

            extra_csv_columns = [
                col for col in expected_df.columns
                if col not in EXPECTED_COLUMNS
            ]

            csv_schema_valid = (
                not missing_csv_columns
                and not extra_csv_columns
            )

            report(
                "CSV schema validation",
                csv_schema_valid,
                f"Missing: {missing_csv_columns}, "
                f"Extra: {extra_csv_columns}"
            )

            if not csv_schema_valid:
                raise ValueError("CSV schema mismatch")

            missing_columns = [
                col for col in EXPECTED_COLUMNS
                if col not in actual_columns
            ]

            extra_columns = [
                col for col in actual_columns
                if col not in EXPECTED_COLUMNS
            ]

            schema_valid = (
                len(missing_columns) == 0
                and len(extra_columns) == 0
            )

            report(
                "Schema validation",
                schema_valid,
                f"Expected: {len(EXPECTED_COLUMNS)}, "
                f"Actual: {len(actual_columns)}"
            )

            if not schema_valid:
                raise ValueError(
                    f"Schema mismatch. Missing: {missing_columns}, "
                    f"Extra: {extra_columns}"
                )

            pk_info = inspector.get_pk_constraint(TABLE_NAME)
            pk_columns = pk_info.get("constrained_columns") or []
            pk_valid = pk_columns == ["sale_id"]

            report(
                "Primary key constraint",
                pk_valid,
                f"Primary key columns: {pk_columns}"
            )

            # ----------------------------------
            # Load database records
            # ----------------------------------

            db_df = pd.read_sql_query(
                text(f"SELECT * FROM {TABLE_NAME}"),
                connection
            )

            # ----------------------------------
            # 2. RECORD COUNT
            # ----------------------------------

            print("\n2. RECORD COUNT VALIDATION")

            expected_count = len(expected_df)
            actual_count = len(db_df)

            report(
                "Record count",
                expected_count == actual_count,
                f"CSV: {expected_count}, PostgreSQL: {actual_count}"
            )

            # ----------------------------------
            # 3. PRIMARY KEY VALIDATION
            # ----------------------------------

            print("\n3. PRIMARY KEY VALIDATION")

            duplicate_count = db_df["sale_id"].duplicated().sum()

            report(
                "Unique sale IDs",
                duplicate_count == 0,
                f"Duplicate IDs: {duplicate_count}"
            )

            null_pk_count = db_df["sale_id"].isnull().sum()

            report(
                "Primary key NULL check",
                null_pk_count == 0,
                f"NULL IDs: {null_pk_count}"
            )

            # ----------------------------------
            # 4. NULL VALIDATION
            # ----------------------------------

            print("\n4. NULL VALIDATION")

            null_count = db_df[EXPECTED_COLUMNS].isnull().sum().sum()

            report(
                "No missing values",
                null_count == 0,
                f"Total NULL values: {null_count}"
            )

            # ----------------------------------
            # 5. FOREIGN KEY VALIDATION
            # ----------------------------------

            print("\n5. FOREIGN KEY VALIDATION")

            foreign_key_queries = {
                "Customer references": """
                    SELECT COUNT(*)
                    FROM sales_analytics a
                    LEFT JOIN customers c
                    ON a.customer_id = c.customer_id
                    WHERE c.customer_id IS NULL
                """,

                "Product references": """
                    SELECT COUNT(*)
                    FROM sales_analytics a
                    LEFT JOIN products p
                    ON a.product_id = p.product_id
                    WHERE p.product_id IS NULL
                """,

                "Sales rep references": """
                    SELECT COUNT(*)
                    FROM sales_analytics a
                    LEFT JOIN sales_reps r
                    ON a.rep_id = r.rep_id
                    WHERE r.rep_id IS NULL
                """,

                "Region references": """
                    SELECT COUNT(*)
                    FROM sales_analytics a
                    LEFT JOIN regions r
                    ON a.region_id = r.region_id
                    WHERE r.region_id IS NULL
                """,

                "Rep region references": """
                    SELECT COUNT(*)
                    FROM sales_analytics a
                    LEFT JOIN regions r
                    ON a.rep_region_id = r.region_id
                    WHERE r.region_id IS NULL
                """,
            }

            for name, query in foreign_key_queries.items():

                invalid_count = connection.execute(
                    text(query)
                ).scalar_one()

                report(
                    name,
                    invalid_count == 0,
                    f"Invalid references: {invalid_count}"
                )

            # ----------------------------------
            # 6. REGIONAL CONSISTENCY
            # ----------------------------------

            print("\n6. REGIONAL CONSISTENCY")

            regional_mismatches = (
                db_df["region_id"] != db_df["rep_region_id"]
            ).sum()

            report(
                "Regional consistency",
                regional_mismatches == 0,
                f"Mismatches: {regional_mismatches}"
            )

            # ----------------------------------
            # 7. NUMERIC VALIDATION
            # ----------------------------------

            print("\n7. NUMERIC VALIDATION")

            numeric_values = db_df[
                NUMERIC_COLUMNS
            ].to_numpy(dtype=float)

            numeric_valid = np.isfinite(
                numeric_values
            ).all()

            report(
                "Finite numeric values",
                numeric_valid
            )

            invalid_quantity = (
                db_df["quantity"] <= 0
            ).sum()

            invalid_price = (
                db_df["unit_price"] <= 0
            ).sum()

            invalid_discount = (
                (db_df["discount_pct"] < 0)
                | (db_df["discount_pct"] > 15)
            ).sum()

            report(
                "Positive quantities",
                invalid_quantity == 0,
                f"Invalid quantities: {invalid_quantity}"
            )

            report(
                "Positive unit prices",
                invalid_price == 0,
                f"Invalid prices: {invalid_price}"
            )

            report(
                "Discount range",
                invalid_discount == 0,
                f"Invalid discounts: {invalid_discount}"
            )

            # ----------------------------------
            # 8. FINANCIAL VALIDATION
            # ----------------------------------

            print("\n8. FINANCIAL VALIDATION")

            financial_df = pd.read_sql_query(
                text("""
                    SELECT
                        a.sale_id,
                        a.quantity,
                        a.unit_price,
                        a.total_revenue,
                        a.total_cost,
                        a.gross_profit,
                        a.profit_margin_pct,
                        a.discount_pct,
                        p.cost AS product_cost,
                        p.price AS product_price

                    FROM sales_analytics a

                    LEFT JOIN products p
                    ON a.product_id = p.product_id
                """),
                connection
            )

            # Revenue = quantity * unit price

            expected_revenue = (
                financial_df["quantity"]
                * financial_df["unit_price"]
            ).round(2)

            revenue_valid = close_enough(
                financial_df["total_revenue"],
                expected_revenue
            )

            report(
                "Revenue calculations",
                revenue_valid
            )

            # Cost = quantity * product cost

            expected_cost = (
                financial_df["quantity"]
                * financial_df["product_cost"]
            ).round(2)

            cost_valid = close_enough(
                financial_df["total_cost"],
                expected_cost
            )

            report(
                "Cost calculations",
                cost_valid
            )

            # Profit = revenue - cost

            expected_profit = (
                financial_df["total_revenue"]
                - financial_df["total_cost"]
            ).round(2)

            profit_valid = close_enough(
                financial_df["gross_profit"],
                expected_profit
            )

            report(
                "Gross profit calculations",
                profit_valid
            )

            # Margin = profit / revenue * 100

            expected_margin = (
                financial_df["gross_profit"]
                .div(
                    financial_df["total_revenue"].where(
                        financial_df["total_revenue"] != 0
                    )
                )
                * 100
            ).round(2)

            margin_valid = close_enough(
                financial_df["profit_margin_pct"],
                expected_margin
            )

            report(
                "Profit margin calculations",
                margin_valid
            )

            # Discount = (original price - selling price)
            #            / original price * 100

            expected_discount = (
                (
                    financial_df["product_price"]
                    - financial_df["unit_price"]
                )
                .div(
                    financial_df["product_price"].where(
                        financial_df["product_price"] != 0
                    )
                )
                * 100
            ).round(2)

            discount_valid = close_enough(
                financial_df["discount_pct"],
                expected_discount
            )

            report(
                "Discount calculations",
                discount_valid
            )

            # ----------------------------------
            # 9. DATE VALIDATION
            # ----------------------------------

            print("\n9. DATE VALIDATION")

            for column in DATE_COLUMNS:

                invalid_dates = pd.to_datetime(
                    db_df[column],
                    errors="coerce"
                ).isna().sum()

                report(
                    f"{column} validity",
                    invalid_dates == 0,
                    f"Invalid dates: {invalid_dates}"
                )

            # ----------------------------------
            # 10. CSV VS DATABASE COMPARISON
            # ----------------------------------

            print("\n10. DATA CONSISTENCY VALIDATION")

            expected_sorted = (
                expected_df
                .sort_values("sale_id")
                .reset_index(drop=True)
            )

            actual_sorted = (
                db_df[EXPECTED_COLUMNS]
                .sort_values("sale_id")
                .reset_index(drop=True)
            )

            comparison_results = {}

            if expected_count == actual_count:

                # String comparisons

                for column in STRING_COLUMNS:

                    comparison_results[column] = (
                        expected_sorted[column]
                        .astype("string")
                        .equals(
                            actual_sorted[column].astype("string")
                        )
                    )

                # Date comparisons

                for column in DATE_COLUMNS:

                    expected_dates = pd.to_datetime(
                        expected_sorted[column],
                        errors="coerce"
                    )

                    actual_dates = pd.to_datetime(
                        actual_sorted[column],
                        errors="coerce"
                    )

                    matches = (
                        expected_dates.dt.strftime("%Y-%m-%d")
                        == actual_dates.dt.strftime("%Y-%m-%d")
                    )

                    comparison_results[column] = matches.all()

                # Numeric comparisons

                for column in NUMERIC_COLUMNS:

                    comparison_results[column] = close_enough(
                        expected_sorted[column],
                        actual_sorted[column]
                    )

            else:

                comparison_results = {
                    col: False for col in EXPECTED_COLUMNS
                }

            for column, passed in comparison_results.items():

                report(
                    f"CSV vs DB: {column}",
                    passed
                )

            data_consistency = all(
                comparison_results.values()
            )

            report(
                "Complete CSV-DB consistency",
                data_consistency
            )

        # --------------------------------------
        # 11. FINAL VALIDATION
        # --------------------------------------

        print("\n========== FINAL VALIDATION ==========\n")

        for name, passed in checks.items():

            print(
                f"{name}: {'PASS' if passed else 'FAIL'}"
            )

        overall_passed = all(checks.values())

        print("\n======================================")

        print(
            "DATABASE VALIDATION:",
            "PASSED" if overall_passed else "FAILED"
        )

        print(
            f"Checks passed: {sum(checks.values())}/{len(checks)}"
        )

        print("======================================")

        if not overall_passed:
            sys.exit(1)

    except Exception as error:

        print("\nDATABASE VALIDATION ERROR")
        print("Error:", error)

        sys.exit(1)

    finally:

        engine.dispose()


if __name__ == "__main__":
    main()
