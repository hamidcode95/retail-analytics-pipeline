
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data" / "processed"

def load(name):
    return pd.read_csv(DATA / name)

customers = load("dim_customers.csv")
categories = load("dim_categories.csv")
products = load("dim_products.csv")
branches = load("dim_branches.csv")
sales = load("fact_sales.csv")
inventory = load("fact_inventory_snapshot.csv")
rejected = load("rejected_records/rejected_inventory.csv")

checks = {
    "Unique customer keys": customers.customer_key.is_unique,
    "Unique category keys": categories.category_key.is_unique,
    "Unique product keys": products.product_key.is_unique,
    "Unique branch keys": branches.branch_key.is_unique,
    "Unique sale IDs": sales.sale_id.is_unique,

    "Valid customer foreign keys":
        sales.customer_key.isin(customers.customer_key).all(),

    "Valid product foreign keys":
        sales.product_key.isin(products.product_key).all(),

    "Valid branch foreign keys":
        sales.branch_key.isin(branches.branch_key).all(),

    "Valid product-category foreign keys":
        products.category_key.isin(categories.category_key).all(),

    "Valid inventory product keys":
        inventory.product_key.isin(products.product_key).all(),

    "Valid inventory branch keys":
        inventory.branch_key.isin(branches.branch_key).all(),

    "Unique inventory snapshots":
        not inventory.duplicated(
            ["product_key", "branch_key", "inventory_snapshot_date"]
        ).any(),

    "Non-negative inventory":
        (inventory.stock_quantity >= 0).all(),
}

print("\nDATA QUALITY CHECKS")
print("=" * 45)

for name, passed in checks.items():
    print(f"{'PASS' if passed else 'FAIL'} | {name}")

print("\nCOUNTS")
print("=" * 45)

print("Sales:", len(sales))
print("Inventory snapshots:", len(inventory))
print("Rejected inventory:", len(rejected))

print("\nINVENTORY REJECTION ANALYSIS")
print("=" * 45)

print("Negative stock:",
      (rejected.stock_quantity < 0).sum())

print("Negative reorder level:",
      (rejected.reorder_level < 0).sum())

print("Null stock:",
      rejected.stock_quantity.isna().sum())

print("Null reorder level:",
      rejected.reorder_level.isna().sum())

print("All checks passed:", all(checks.values()))
