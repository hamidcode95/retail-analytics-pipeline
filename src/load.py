from pathlib import Path

import pandas as pd
from sqlalchemy import text

from src.config import engine, PROJECT_ROOT


DATA_DIR = PROJECT_ROOT / "data" / "processed"

# CSV file -> PostgreSQL table
TABLES = [
    ("dim_categories.csv", "dim_categories"),
    ("dim_customers.csv", "dim_customers"),
    ("dim_branches.csv", "dim_branches"),
    ("dim_products.csv", "dim_products"),
    ("fact_sales.csv", "fact_sales"),
    ("fact_inventory_snapshot.csv", "fact_inventory_snapshot"),
]

# Tables are truncated together so foreign-key dependencies are respected.
TRUNCATE_SQL = """
TRUNCATE TABLE
    retail.fact_sales,
    retail.fact_inventory_snapshot,
    retail.dim_products,
    retail.dim_customers,
    retail.dim_branches,
    retail.dim_categories;
"""

DATE_COLUMNS = {
    "dim_customers": ["signup_date"],
    "fact_sales": ["sale_date"],
    "fact_inventory_snapshot": ["inventory_snapshot_date"],
}


def load_table(connection, csv_file, table_name):
    file_path = DATA_DIR / csv_file

    if not file_path.exists():
        raise FileNotFoundError(f"CSV file not found: {file_path}")

    print(f"\nLoading {table_name}...")

    total_rows = 0

    read_options = {"chunksize": 50000}

    if table_name == "dim_customers":
        read_options["dtype"] = {"phone": "string"}

    for chunk in pd.read_csv(file_path, **read_options):

        # Convert date columns to Python date objects.
        for column in DATE_COLUMNS.get(table_name, []):
            chunk[column] = pd.to_datetime(
                chunk[column],
                errors="raise"
            ).dt.date

        # Phone numbers are identifiers, not numeric values.
        # Remove the trailing .0 introduced by CSV float conversion.
        if table_name == "dim_customers":
            chunk["phone"] = chunk["phone"].str.replace(
                r"\.0$",
                "",
                regex=True
            )

        chunk.to_sql(
            name=table_name,
            schema="retail",
            con=connection,
            if_exists="append",
            index=False,
            chunksize=2000,
            method="multi",
        )

        total_rows += len(chunk)

        print(f"  Loaded {total_rows:,} rows...", end="\r")

    print(f"  Completed: {total_rows:,} rows")

    return total_rows


def load_data():
    print("=" * 60)
    print("RETAIL ANALYTICS - DATA LOADING")
    print("=" * 60)

    loaded_rows = {}

    # All operations are part of one transaction.
    # Any failure rolls back the complete refresh.
    with engine.begin() as connection:

        print("\nClearing existing warehouse data...")
        connection.execute(text(TRUNCATE_SQL))
        print("Existing data cleared.")

        for csv_file, table_name in TABLES:
            loaded_rows[table_name] = load_table(
                connection,
                csv_file,
                table_name
            )

        print("\nVerifying database row counts...")

        for table_name in loaded_rows:
            count = connection.execute(
                text(f"SELECT COUNT(*) FROM retail.{table_name}")
            ).scalar_one()

            print(f"{table_name}: {count:,} rows")

            if count != loaded_rows[table_name]:
                raise RuntimeError(
                    f"Row count mismatch in {table_name}: "
                    f"expected {loaded_rows[table_name]}, got {count}"
                )

    print("\n" + "=" * 60)
    print("DATA LOADING COMPLETED SUCCESSFULLY")
    print("=" * 60)


if __name__ == "__main__":
    try:
        load_data()
    except Exception as error:
        print("\nDATA LOADING FAILED")
        print(type(error).__name__, error)
        raise
    finally:
        engine.dispose()
