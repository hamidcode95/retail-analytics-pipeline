
from pathlib import Path
import logging

import pandas as pd


# ------------------------|
# 1. Project configuration|
# ------------------------|

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_FILE = (
    PROJECT_ROOT/ "data"/ "raw"/ "retail_transactions_denormalized.csv")

REPORT_DIR = PROJECT_ROOT / "reports"
PROFILE_REPORT = REPORT_DIR / "data_profile.txt"


# -------------------|
# 2. Required columns|
# -------------------|

REQUIRED_COLUMNS = [
    "sale_id",
    "sale_date",
    "customer_id",
    "customer_first_name",
    "customer_last_name",
    "customer_email",
    "customer_phone",
    "customer_city",
    "customer_signup_date",
    "product_id",
    "product_name",
    "category_name",
    "unit_cost",
    "unit_price",
    "branch_id",
    "branch_name",
    "branch_city",
    "sales_channel",
    "quantity",
    "discount_percent",
    "payment_method",
    "inventory_snapshot_date",
    "stock_quantity",
    "reorder_level",
]


# ------------------------|
# 3. Logging configuration|
# ------------------------|

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

logger = logging.getLogger(__name__)


# ---------------|
# 4. Extract data|
# ---------------|

def extract_data() -> pd.DataFrame:

    logger.info("Starting data extraction...")

    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA_FILE}"
        )

    logger.info("Dataset found: %s", DATA_FILE)

    df = pd.read_csv(
        DATA_FILE,
        low_memory=False,
        dtype={
            "customer_phone": "string"
        }
    )

    logger.info(
        "Extraction completed successfully."
    )

    logger.info("Rows: %s", len(df))
    logger.info("Columns: %s", len(df.columns))

    missing_columns = (
        set(REQUIRED_COLUMNS) - set(df.columns)
    )

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    logger.info("All required columns are present.")

    return df


# -----------------|
# 5. Data profiling|
# -----------------|

def profile_data(df: pd.DataFrame) -> None:

    logger.info("Starting data profiling...")

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    report = []

    # Dataset dimensions
    report.append("DATASET PROFILE")
    report.append("=" * 50)

    report.append(f"Total rows: {len(df)}")
    report.append(f"Total columns: {len(df.columns)}")

    # Column information
    report.append("\nCOLUMN INFORMATION")
    report.append("=" * 50)

    report.append(
        df.dtypes.to_string()
    )

    # Missing values
    report.append("\nMISSING VALUES")
    report.append("=" * 50)

    null_counts = df.isnull().sum()

    null_summary = pd.DataFrame({
        "missing_count": null_counts,
        "missing_percent": (
            null_counts / len(df) * 100
        ).round(2)
    })

    report.append(
        null_summary.to_string()
    )

    # Exact duplicate rows
    exact_duplicates = df.duplicated().sum()

    report.append("\nDUPLICATE ROWS")
    report.append("=" * 50)

    report.append(
        f"Exact duplicate rows: {exact_duplicates}"
    )

    # Duplicate sale IDs
    duplicate_sale_ids = df[
        df["sale_id"].duplicated(keep=False)
    ]

    report.append(
        "Rows involved in duplicate sale IDs: "
        f"{len(duplicate_sale_ids)}"
    )

    report.append(
        "Number of duplicated sale IDs: "
        f"{duplicate_sale_ids['sale_id'].nunique()}"
    )

    # Numeric statistics
    report.append("\nNUMERIC STATISTICS")
    report.append("=" * 50)

    numeric_stats = df.describe(
        include="number"
    )

    report.append(
        numeric_stats.to_string()
    )

    # Save report
    PROFILE_REPORT.write_text(
        "\n".join(report),
        encoding="utf-8"
    )

    logger.info(
        "Data profiling completed."
    )

    logger.info(
        "Profile report saved to: %s",
        PROFILE_REPORT
    )


# -----------------|
# 6. Main execution|
# -----------------|

if __name__ == "__main__":

    df = extract_data()

    profile_data(df)

    print("\nData extraction and profiling completed!")
