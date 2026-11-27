import csv
from pathlib import Path
from datetime import date
from decimal import Decimal

from sqlalchemy import create_engine, text


# ==========================================
# 1. DATABASE CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

DATABASE_URL = "postgresql+psycopg:///nexus"

engine = create_engine(DATABASE_URL)


# ==========================================
# 2. DATASET CONFIGURATION
# ==========================================

TABLE_CONFIG = [
    {
        "table": "regions",
        "file": "regions.csv",
        "pk": "region_id",
        "columns": ["region_id", "region_name"],
        "converters": {}
    },
    {
        "table": "customers",
        "file": "customers.csv",
        "pk": "customer_id",
        "columns": [
            "customer_id", "segment", "region_id",
            "join_date", "status"
        ],
        "converters": {
            "join_date": date.fromisoformat
        }
    },
    {
        "table": "products",
        "file": "products.csv",
        "pk": "product_id",
        "columns": [
            "product_id", "category", "price", "cost"
        ],
        "converters": {
            "price": Decimal,
            "cost": Decimal
        }
    },
    {
        "table": "sales_reps",
        "file": "sales_reps.csv",
        "pk": "rep_id",
        "columns": [
            "rep_id", "region_id", "hire_date"
        ],
        "converters": {
            "hire_date": date.fromisoformat
        }
    },
    {
        "table": "sales",
        "file": "sales.csv",
        "pk": "sale_id",
        "columns": [
            "sale_id", "customer_id", "product_id",
            "rep_id", "sale_date", "quantity", "unit_price"
        ],
        "converters": {
            "sale_date": date.fromisoformat,
            "quantity": int,
            "unit_price": Decimal
        }
    }
]


# ==========================================
# 2B. ANALYTICS DATASET CONFIGURATION
# ==========================================

ANALYTICS_CONFIG = {
    "table": "sales_analytics",
    "file": "sales_cleaned.csv",
    "pk": "sale_id",
    "columns": [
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
        "discount_pct"
    ],
    "converters": {
        "sale_date": date.fromisoformat,
        "join_date": date.fromisoformat,
        "hire_date": date.fromisoformat,
        "quantity": int,
        "unit_price": Decimal,
        "total_revenue": Decimal,
        "total_cost": Decimal,
        "gross_profit": Decimal,
        "profit_margin_pct": Decimal,
        "discount_pct": Decimal
    }
}


# ==========================================
# 3. READ AND PREPARE CSV DATA
# ==========================================

def read_csv_data(config):

    if config["table"] == "sales_analytics":
        file_path = PROCESSED_DIR / config["file"]
    else:
        file_path = RAW_DIR / config["file"]

    with open(file_path, "r", newline="", encoding="utf-8") as file:

        reader = csv.DictReader(file)

        if reader.fieldnames != config["columns"]:
            raise ValueError(
                f"Column mismatch in {config['file']}"
            )

        records = []

        for row in reader:

            record = {}

            for column in config["columns"]:

                value = row[column]
                converter = config["converters"].get(column)

                if converter:
                    value = converter(value)

                record[column] = value

            records.append(record)

    if not records:
        raise ValueError(
            f"No records found in {config['file']}"
        )

    primary_keys = [
        record[config["pk"]] for record in records
    ]

    if len(primary_keys) != len(set(primary_keys)):
        raise ValueError(
            f"Duplicate primary keys in {config['file']}"
        )

    return records


# ==========================================
# 4. LOAD DATA INTO POSTGRESQL
# ==========================================

def load_table(connection, config):

    table = config["table"]
    columns = config["columns"]
    primary_key = config["pk"]

    records = read_csv_data(config)

    column_names = ", ".join(columns)

    placeholders = ", ".join(
        f":{column}" for column in columns
    )

    update_columns = [
        column for column in columns
        if column != primary_key
    ]

    update_clause = ", ".join(
        f"{column} = EXCLUDED.{column}"
        for column in update_columns
    )

    insert_query = f"""
        INSERT INTO {table} ({column_names})
        VALUES ({placeholders})
        ON CONFLICT ({primary_key})
        DO UPDATE SET {update_clause}
    """

    connection.execute(
        text(insert_query),
        records
    )

    db_count = connection.execute(
        text(f"SELECT COUNT(*) FROM {table}")
    ).scalar_one()

    if db_count != len(records):
        raise RuntimeError(
            f"Record count mismatch in {table}. "
            f"Expected: {len(records)}, Found: {db_count}"
        )

    print(
        f"{table:<15} | "
        f"Loaded: {len(records):>5} | "
        f"Verified: {db_count:>5}"
    )

    return len(records)


# ==========================================
# 5. MAIN EXECUTION
# ==========================================

def main():

    print("\n========== NEXUS DATABASE LOADING ==========\n")

    total_records = 0

    try:

        with engine.begin() as connection:

            # Load five normalized tables
            for config in TABLE_CONFIG:

                count = load_table(connection, config)

                total_records += count

            # Load denormalized analytics table
            count = load_table(connection, ANALYTICS_CONFIG)
            total_records += count

        print("\n============================================")
        print("DATABASE LOADING COMPLETED SUCCESSFULLY")
        print("Total records loaded:", total_records)
        print("============================================")

    except Exception as error:

        print("\nDATABASE LOADING FAILED")
        print("Error:", error)
        print("Transaction rolled back.")

        raise

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
