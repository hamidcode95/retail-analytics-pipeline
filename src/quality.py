from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data" / "processed"
REJECTED_DIR = DATA_DIR / "rejected_records"

REQUIRED_COLUMNS = {
    "dim_customers": ["customer_key", "customer_id"],
    "dim_categories": ["category_key", "category_name"],
    "dim_products": [
        "product_key", "product_id", "category_key",
        "unit_cost", "unit_price"
    ],
    "dim_branches": ["branch_key", "branch_id"],
    "fact_sales": [
        "sale_id", "sale_date", "customer_key",
        "product_key", "branch_key", "quantity",
        "unit_cost", "unit_price", "discount_percent",
        "gross_revenue", "discount_amount", "net_revenue",
        "gross_profit"
    ],
    "fact_inventory_snapshot": [
        "product_key", "branch_key",
        "inventory_snapshot_date",
        "stock_quantity", "reorder_level"
    ],
}


def load_tables():
    tables = {}

    for table, columns in REQUIRED_COLUMNS.items():
        path = DATA_DIR / f"{table}.csv"

        if not path.exists():
            raise FileNotFoundError(f"Missing file: {path}")

        df = pd.read_csv(path)

        missing = set(columns) - set(df.columns)
        if missing:
            raise ValueError(
                f"{table} is missing columns: {sorted(missing)}"
            )

        tables[table] = df

    return tables


def run_quality_checks():
    print("=" * 60)
    print("RETAIL ANALYTICS - DATA QUALITY REPORT")
    print("=" * 60)

    t = load_tables()

    customers = t["dim_customers"]
    categories = t["dim_categories"]
    products = t["dim_products"]
    branches = t["dim_branches"]
    sales = t["fact_sales"]
    inventory = t["fact_inventory_snapshot"]

    checks = {}

    # Primary keys and unique identifiers
    checks["Unique customer keys"] = customers.customer_key.is_unique
    checks["Unique category keys"] = categories.category_key.is_unique
    checks["Unique product keys"] = products.product_key.is_unique
    checks["Unique branch keys"] = branches.branch_key.is_unique
    checks["Unique sale IDs"] = sales.sale_id.is_unique

    # Required fields must not be null
    for table_name, columns in REQUIRED_COLUMNS.items():
        df = t[table_name]
        for column in columns:
            checks[f"No nulls: {table_name}.{column}"] = (
                df[column].notna().all()
            )

    # Foreign keys
    checks["Sales -> customers"] = (
        sales.customer_key.isin(customers.customer_key).all()
    )
    checks["Sales -> products"] = (
        sales.product_key.isin(products.product_key).all()
    )
    checks["Sales -> branches"] = (
        sales.branch_key.isin(branches.branch_key).all()
    )
    checks["Products -> categories"] = (
        products.category_key.isin(categories.category_key).all()
    )
    checks["Inventory -> products"] = (
        inventory.product_key.isin(products.product_key).all()
    )
    checks["Inventory -> branches"] = (
        inventory.branch_key.isin(branches.branch_key).all()
    )

    # Duplicate inventory snapshots
    checks["Unique inventory snapshots"] = not inventory.duplicated(
        ["product_key", "branch_key", "inventory_snapshot_date"]
    ).any()

    # Sales business rules
    checks["Positive sales quantity"] = (sales.quantity > 0).all()
    checks["Non-negative sales unit cost"] = (sales.unit_cost >= 0).all()
    checks["Positive sales unit price"] = (sales.unit_price > 0).all()
    checks["Discount between 0 and 25"] = (
        sales.discount_percent.between(0, 25).all()
    )

    # Financial calculations (tolerance for rounding)
    tolerance = 0.001

    checks["Valid gross revenue"] = (
        (
            sales.gross_revenue -
            sales.quantity * sales.unit_price
        ).abs() <= tolerance
    ).all()

    checks["Valid net revenue"] = (
        (
            sales.net_revenue -
            (sales.gross_revenue - sales.discount_amount)
        ).abs() <= tolerance
    ).all()

    checks["Valid gross profit"] = (
        (
            sales.gross_profit -
            (
                sales.net_revenue -
                sales.quantity * sales.unit_cost
            )
        ).abs() <= tolerance
    ).all()

    # Inventory rules
    checks["Non-negative stock"] = (
        inventory.stock_quantity >= 0
    ).all()
    checks["Non-negative reorder level"] = (
        inventory.reorder_level >= 0
    ).all()

    # Print check results
    passed = sum(checks.values())
    failed = len(checks) - passed

    for name, result in checks.items():
        status = "PASS" if result else "FAIL"
        print(f"{status:4} | {name}")

    print("-" * 60)
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Total checks: {len(checks)}")

    # Rejected records summary
    rejected_sales_path = REJECTED_DIR / "rejected_sales.csv"
    rejected_inventory_path = REJECTED_DIR / "rejected_inventory.csv"

    rejected_sales = (
        len(pd.read_csv(rejected_sales_path))
        if rejected_sales_path.exists() else 0
    )
    rejected_inventory = (
        len(pd.read_csv(rejected_inventory_path))
        if rejected_inventory_path.exists() else 0
    )

    print(f"Rejected sales records: {rejected_sales:,}")
    print(f"Rejected inventory records: {rejected_inventory:,}")

    print("-" * 60)

    if failed:
        failed_checks = [
            name for name, result in checks.items() if not result
        ]
        raise RuntimeError(
            "Data quality validation failed: "
            + ", ".join(failed_checks)
        )

    print("ALL DATA QUALITY CHECKS PASSED")
    return checks


if __name__ == "__main__":
    run_quality_checks()
