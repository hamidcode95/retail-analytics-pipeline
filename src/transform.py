
from pathlib import Path
import logging

import numpy as np
import pandas as pd


# ================|
# 1. PROJECT PATHS|
# ================|

ROOT = Path(__file__).resolve().parents[1]

RAW_FILE = (
    ROOT / "data" / "raw"/ "retail_transactions_denormalized.csv")

OUTPUT_DIR = ROOT / "data" / "processed"

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# ==========|
# 2. LOGGING|
# ==========|

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


# ===============|
# 3. DATE PARSING|
# ===============|

def parse_mixed_date(series):

    values = series.astype("string").str.strip()

    result = pd.Series(
        pd.NaT,
        index=series.index,
        dtype="datetime64[ns]"
    )

    # Format: YYYY-MM-DD or YYYY/MM/DD
    mask = values.str.match(
        r"^\d{4}[-/]\d{1,2}[-/]\d{1,2}$",
        na=False
    )

    result.loc[mask] = pd.to_datetime(
        values.loc[mask].str.replace(
            "/", "-", regex=False
        ),
        format="%Y-%m-%d",
        errors="coerce"
    )

    # Format: DD-MM-YYYY
    mask = values.str.match(
        r"^\d{1,2}-\d{1,2}-\d{4}$",
        na=False
    )

    result.loc[mask] = pd.to_datetime(
        values.loc[mask],
        format="%d-%m-%Y",
        errors="coerce"
    )

    # Format: MM/DD/YYYY
    mask = values.str.match(
        r"^\d{1,2}/\d{1,2}/\d{4}$",
        na=False
    )

    result.loc[mask] = pd.to_datetime(
        values.loc[mask],
        format="%m/%d/%Y",
        errors="coerce"
    )

    return result


# ===================|
# 4. STANDARDIZE DATA|
# ===================|

def standardize_data(df):

    logger.info("Standardizing data...")

    # Standardize column names
    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )

    # Clean text columns
    text_columns = df.select_dtypes(
        include=["object", "string"]
    ).columns

    for col in text_columns:

        df[col] = df[col].astype("string").str.strip()

    # Normalize city names
    for col in [
        "customer_city",
        "branch_city"
    ]:

        df[col] = df[col].str.title()

    # Normalize product and category names
    for col in [
        "product_name",
        "category_name",
        "customer_first_name",
        "customer_last_name",
        "branch_name"
    ]:

        df[col] = df[col].str.title()

    # Normalize email addresses
    df["customer_email"] = (
        df["customer_email"].str.lower()
    )

    # Normalize payment and sales channels
    df["payment_method"] = (
        df["payment_method"].str.lower()
    )

    df["sales_channel"] = (
        df["sales_channel"].str.lower()
    )

    # Parse dates
    date_columns = [
        "sale_date",
        "customer_signup_date",
        "inventory_snapshot_date"
    ]

    for col in date_columns:

        df[col] = parse_mixed_date(df[col])

    logger.info("Standardization completed.")

    return df


# ==========================|
# 5. REMOVE EXACT DUPLICATES|
# ==========================|

def remove_exact_duplicates(df):

    before = len(df)

    df = df.drop_duplicates().copy()

    removed = before - len(df)

    logger.info(
        "Exact duplicate rows removed: %s",
        removed
    )

    return df


# ===========================|
# 6. DETECT CONFLICTING SALES|
# ===========================|

def detect_conflicting_sales(df):

    logger.info("Checking sale ID conflicts...")

    transaction_columns = [
        "sale_date",
        "customer_id",
        "product_id",
        "branch_id",
        "quantity",
        "unit_cost",
        "unit_price",
        "discount_percent",
        "payment_method",
        "sales_channel"
    ]

    variations = (
        df.groupby("sale_id")[
            transaction_columns
        ]
        .nunique(dropna=False)
    )

    conflicting_ids = variations.index[
        variations.gt(1).any(axis=1)
    ]

    conflict_mask = df["sale_id"].isin(
        conflicting_ids
    )

    logger.info(
        "Conflicting sale IDs: %s",
        len(conflicting_ids)
    )

    return conflict_mask


# =================|
# 7. VALIDATE SALES|
# =================|

def validate_sales(df):

    logger.info("Validating sales records...")

    reasons = df["reject_reason"].copy()

    def add_reason(mask, message):

        reasons.loc[mask] += message + "; "

    # Invalid prices
    add_reason(
        df["unit_price"].isna()
        | (df["unit_price"] <= 0),
        "invalid_unit_price"
    )

    # Invalid costs
    add_reason(
        df["unit_cost"].isna()
        | (df["unit_cost"] <= 0),
        "invalid_unit_cost"
    )

    # Invalid quantity
    add_reason(
        df["quantity"].isna()
        | (df["quantity"] <= 0),
        "invalid_quantity"
    )

    # Invalid discount
    add_reason(
        df["discount_percent"].isna()
        | (df["discount_percent"] < 0)
        | (df["discount_percent"] > 100),
        "invalid_discount"
    )

    # Invalid sale date
    add_reason(
        df["sale_date"].isna(),
        "invalid_sale_date"
    )

    # Missing identifiers
    for col in [
        "sale_id",
        "customer_id",
        "product_id",
        "branch_id"
    ]:

        add_reason(
            df[col].isna() | df[col].eq(""),
            f"missing_{col}"
        )

    df["reject_reason"] = reasons

    return df


# ===============================|
# 8. MAIN TRANSFORMATION PIPELINE|
# ===============================|

def transform_data():

    logger.info("Starting transformation...")

    # Read source data
    df = pd.read_csv(
        RAW_FILE,
        low_memory=False,
        dtype={
            "customer_phone": "string"
        }
    )

    logger.info(
        "Raw rows: %s",
        len(df)
    )

    # Remove exact duplicates first
    df = remove_exact_duplicates(df)

    # Standardize
    df = standardize_data(df)

    
    # Initialize rejection reason column
    df["reject_reason"] = ""

    # Detect conflicting sale IDs
    conflict_mask = detect_conflicting_sales(df)

    df.loc[
        conflict_mask,
        "reject_reason"
    ] += "conflicting_sale_id; "

    # Validate sales
    df = validate_sales(df)

    # Identify rejected records
    rejected_mask = (
        df["reject_reason"].str.len() > 0
    )

    rejected = df.loc[
        rejected_mask
    ].copy()

    # Identify valid sales
    clean = df.loc[
        ~rejected_mask
    ].copy()

    # Save outputs
    rejected_dir = (
        OUTPUT_DIR / "rejected_records"
    )

    rejected_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    rejected.to_csv(
        rejected_dir / "rejected_sales.csv",
        index=False
    )

    clean.drop(
        columns=["reject_reason"]
    ).to_csv(
        OUTPUT_DIR / "cleaned_sales_staging.csv",
        index=False
    )

    logger.info("=" * 45)

    logger.info(
        "Transformation completed."
    )

    logger.info(
        "Clean sales rows: %s",
        len(clean)
    )

    logger.info(
        "Rejected rows: %s",
        len(rejected)
    )

    logger.info(
        "Outputs saved successfully."
    )

    return clean, rejected


if __name__ == "__main__":

    clean, rejected = transform_data()

    print("\nTransformation Summary")
    print("-" * 35)

    print("Clean rows:", len(clean))
    print("Rejected rows:", len(rejected))

    print("\nRejection reasons:")

    print(
        rejected["reject_reason"]
        .value_counts()
        .head(15)
    )
