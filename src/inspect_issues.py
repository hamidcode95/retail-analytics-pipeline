
from pathlib import Path
import pandas as pd


# Project paths
ROOT = Path(__file__).resolve().parents[1]

DATA_FILE = (
    ROOT / "data" / "raw"/ "retail_transactions_denormalized.csv")


def investigate_data():

    print("Loading dataset...")

    df = pd.read_csv(
        DATA_FILE,
        low_memory=False
    )

    print("\n" + "=" * 50)
    print("1. NEGATIVE VALUES")
    print("=" * 50)

    numeric_columns = [
        "unit_cost",
        "unit_price",
        "quantity",
        "stock_quantity",
        "reorder_level"
    ]

    for col in numeric_columns:

        count = (df[col] < 0).sum()

        print(f"{col}: {count} negative values")

    print("\n" + "=" * 50)
    print("2. INVALID DISCOUNTS")
    print("=" * 50)

    invalid_discounts = (
        (df["discount_percent"] < 0)
        | (df["discount_percent"] > 100)
    )

    print(
        "Invalid discount rows:",
        invalid_discounts.sum()
    )

    print("\n" + "=" * 50)
    print("3. SALE ID CONFLICTS")
    print("=" * 50)

    duplicate_rows = df[
        df["sale_id"].duplicated(keep=False)
    ]

    variation = (
        duplicate_rows
        .groupby("sale_id")
        .nunique(dropna=False)
        .drop(columns=["sale_id"], errors="ignore")
    )

    conflicting_ids = variation.index[
        variation.gt(1).any(axis=1)
    ]

    print(
        "Duplicated sale IDs:",
        duplicate_rows["sale_id"].nunique()
    )

    print(
        "Conflicting sale IDs:",
        len(conflicting_ids)
    )

    print("\nSample conflicting records:")

    if len(conflicting_ids) > 0:

        sample = duplicate_rows[
            duplicate_rows["sale_id"].isin(
                conflicting_ids[:5]
            )
        ]

        print(
            sample[
                [
                    "sale_id",
                    "customer_id",
                    "product_id",
                    "quantity",
                    "unit_price"
                ]
            ].to_string(index=False)
        )

    print("\n" + "=" * 50)
    print("4. STANDARDIZATION CHECK")
    print("=" * 50)

    for col in [
        "customer_city",
        "branch_city",
        "category_name",
        "payment_method",
        "sales_channel"
    ]:

        print(f"\n{col}:")

        print(
            df[col]
            .value_counts(dropna=False)
            .head(15)
            .to_string()
        )

    print("\nInvestigation completed!")


if __name__ == "__main__":

    investigate_data()
