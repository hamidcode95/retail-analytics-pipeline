
from pathlib import Path
import logging
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
PROCESSED_DIR = BASE_DIR / "data" / "processed"
REJECTED_DIR = PROCESSED_DIR / "rejected_records"

INPUT_FILE = PROCESSED_DIR / "cleaned_sales_staging.csv"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def mode_value(series):
    """Return the most frequent non-null value."""
    values = series.dropna().mode()
    return values.iloc[0] if not values.empty else None


def build_dimensions(df):
    # ---------------- Customers ----------------
    customers = (
        df.groupby("customer_id")
        .agg(
            first_name=("customer_first_name", mode_value),
            last_name=("customer_last_name", mode_value),
            email=("customer_email", mode_value),
            phone=("customer_phone", mode_value),
            city=("customer_city", mode_value),
            signup_date=("customer_signup_date", mode_value),
        )
        .reset_index()
        .sort_values("customer_id")
    )

    customers.insert(
        0, "customer_key", range(1, len(customers) + 1)
    )

    # ---------------- Categories ----------------
    categories = (
        df[["category_name"]]
        .dropna()
        .drop_duplicates()
        .sort_values("category_name")
        .reset_index(drop=True)
    )

    categories.insert(
        0, "category_key", range(1, len(categories) + 1)
    )

    # ---------------- Products ----------------
    products = (
        df.groupby("product_id")
        .agg(
            product_name=("product_name", mode_value),
            category_name=("category_name", mode_value),
            unit_cost=("unit_cost", "median"),
            unit_price=("unit_price", "median"),
        )
        .reset_index()
        .sort_values("product_id")
    )

    products = products.merge(
        categories,
        on="category_name",
        how="left",
        validate="many_to_one"
    )

    products = products.drop(columns=["category_name"])

    products.insert(
        0, "product_key", range(1, len(products) + 1)
    )

    # ---------------- Branches ----------------
    branches = (
        df.groupby("branch_id")
        .agg(
            branch_name=("branch_name", mode_value),
            branch_city=("branch_city", mode_value),
        )
        .reset_index()
        .sort_values("branch_id")
    )

    branches.insert(
        0, "branch_key", range(1, len(branches) + 1)
    )

    return customers, categories, products, branches


def build_facts(df, customers, products, branches):
    # Stable business ID -> surrogate key mappings
    customer_map = customers.set_index("customer_id")["customer_key"]
    product_map = products.set_index("product_id")["product_key"]
    branch_map = branches.set_index("branch_id")["branch_key"]

    # ---------------- Sales Fact ----------------
    sales = df[
        [
            "sale_id", "sale_date", "customer_id",
            "product_id", "branch_id", "quantity",
            "unit_cost", "unit_price", "discount_percent",
            "payment_method", "sales_channel"
        ]
    ].copy()

    sales["customer_key"] = sales["customer_id"].map(customer_map)
    sales["product_key"] = sales["product_id"].map(product_map)
    sales["branch_key"] = sales["branch_id"].map(branch_map)

    sales["gross_revenue"] = (
        sales["unit_price"] * sales["quantity"]
    )

    sales["discount_amount"] = (
        sales["gross_revenue"]
        * sales["discount_percent"] / 100
    )

    sales["net_revenue"] = (
        sales["gross_revenue"] - sales["discount_amount"]
    )

    sales["gross_profit"] = (
        sales["net_revenue"]
        - sales["unit_cost"] * sales["quantity"]
    )

    sales["margin_percent"] = (
        sales["gross_profit"]
        / sales["net_revenue"].replace(0, pd.NA)
        * 100
    )

    sales = sales[
        [
            "sale_id", "sale_date",
            "customer_key", "product_key", "branch_key",
            "quantity", "unit_cost", "unit_price",
            "discount_percent", "gross_revenue",
            "discount_amount", "net_revenue",
            "gross_profit", "margin_percent",
            "payment_method", "sales_channel"
        ]
    ]

    # ---------------- Inventory Fact ----------------
    inventory = df[
        [
            "product_id", "branch_id",
            "inventory_snapshot_date",
            "stock_quantity", "reorder_level"
        ]
    ].copy()

    inventory["product_key"] = inventory["product_id"].map(product_map)
    inventory["branch_key"] = inventory["branch_id"].map(branch_map)

    inventory_key = [
        "product_id", "branch_id", "inventory_snapshot_date"
    ]

    invalid_inventory = (
        inventory["stock_quantity"].isna()
        | inventory["reorder_level"].isna()
        | (inventory["stock_quantity"] < 0)
        | (inventory["reorder_level"] < 0)
        | inventory["inventory_snapshot_date"].isna()
    )

    rejected_inventory = inventory[invalid_inventory].copy()
    valid_inventory = inventory[~invalid_inventory].copy()

    # Conflicting snapshots must not be resolved arbitrarily.
    conflicts = (
        valid_inventory.groupby(inventory_key)[
            ["stock_quantity", "reorder_level"]
        ]
        .nunique()
        .gt(1)
        .any(axis=1)
    )

    conflicting_keys = conflicts[conflicts].index

    if len(conflicting_keys):
        conflict_index = pd.MultiIndex.from_frame(
            valid_inventory[inventory_key]
        )
        conflict_mask = conflict_index.isin(conflicting_keys)

        rejected_inventory = pd.concat(
            [rejected_inventory, valid_inventory[conflict_mask]],
            ignore_index=True
        )

        valid_inventory = valid_inventory[~conflict_mask]

    inventory_fact = (
        valid_inventory[
            [
                "product_key", "branch_key",
                "inventory_snapshot_date",
                "stock_quantity", "reorder_level"
            ]
        ]
        .drop_duplicates()
        .reset_index(drop=True)
    )

    return sales, inventory_fact, rejected_inventory


def validate_outputs(
    customers, categories, products, branches,
    sales, inventory
):
    assert customers["customer_key"].is_unique
    assert products["product_key"].is_unique
    assert categories["category_key"].is_unique
    assert branches["branch_key"].is_unique

    assert sales["sale_id"].is_unique

    assert sales["customer_key"].notna().all()
    assert sales["product_key"].notna().all()
    assert sales["branch_key"].notna().all()

    assert inventory["product_key"].notna().all()
    assert inventory["branch_key"].notna().all()

    assert (sales["quantity"] > 0).all()
    assert (inventory["stock_quantity"] >= 0).all()

    logger.info("All output quality checks passed.")


def main():
    REJECTED_DIR.mkdir(parents=True, exist_ok=True)

    logger.info("Reading cleaned sales data...")
    df = pd.read_csv(INPUT_FILE)

    logger.info("Building dimension tables...")
    customers, categories, products, branches = build_dimensions(df)

    logger.info("Building fact tables...")
    sales, inventory, rejected_inventory = build_facts(
        df, customers, products, branches
    )

    validate_outputs(
        customers, categories, products, branches,
        sales, inventory
    )

    outputs = {
        "dim_customers.csv": customers,
        "dim_categories.csv": categories,
        "dim_products.csv": products,
        "dim_branches.csv": branches,
        "fact_sales.csv": sales,
        "fact_inventory_snapshot.csv": inventory,
    }

    for filename, data in outputs.items():
        data.to_csv(PROCESSED_DIR / filename, index=False)
        logger.info("Saved %s (%s rows)", filename, len(data))

    rejected_inventory.to_csv(
        REJECTED_DIR / "rejected_inventory.csv",
        index=False
    )

    logger.info(
        "Rejected inventory rows: %s",
        len(rejected_inventory)
    )

    logger.info("Normalization completed successfully.")


if __name__ == "__main__":
    main()
