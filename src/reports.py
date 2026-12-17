from pathlib import Path

import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sqlalchemy import text

from src.config import engine, PROJECT_ROOT


REPORT_DIR = PROJECT_ROOT / "reports"
CHART_DIR = REPORT_DIR / "charts"


def fetch_data(query):
    with engine.connect() as connection:
        return pd.read_sql_query(text(query), connection)


def save_chart(fig, filename):
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    path = CHART_DIR / filename
    fig.tight_layout()
    fig.savefig(path, dpi=160, bbox_inches="tight")
    plt.close(fig)
    print(f"Created: {path.relative_to(PROJECT_ROOT)}")


def daily_revenue_chart():
    df = fetch_data("""
        SELECT
            sale_date,
            SUM(net_revenue) AS daily_revenue
        FROM retail.fact_sales
        GROUP BY sale_date
        ORDER BY sale_date;
    """)

    fig, ax = plt.subplots(figsize=(13, 5))
    ax.plot(
        pd.to_datetime(df["sale_date"]),
        df["daily_revenue"],
        linewidth=1.2
    )
    ax.set_title("Daily Revenue Trend", fontsize=15, weight="bold")
    ax.set_xlabel("Date")
    ax.set_ylabel("Net Revenue")
    ax.grid(True, alpha=0.3)
    save_chart(fig, "daily_revenue.png")


def top_products_chart():
    df = fetch_data("""
        SELECT
            p.product_name,
            SUM(s.net_revenue) AS net_revenue
        FROM retail.fact_sales s
        JOIN retail.dim_products p
            ON s.product_key = p.product_key
        GROUP BY p.product_key, p.product_name
        ORDER BY net_revenue DESC
        LIMIT 10;
    """)

    df = df.sort_values("net_revenue")

    fig, ax = plt.subplots(figsize=(11, 6))
    ax.barh(df["product_name"], df["net_revenue"])
    ax.set_title("Top 10 Products by Net Revenue",
                 fontsize=15, weight="bold")
    ax.set_xlabel("Net Revenue")
    ax.grid(axis="x", alpha=0.3)
    save_chart(fig, "top_10_products.png")


def branch_revenue_chart():
    df = fetch_data("""
        SELECT
            b.branch_name,
            SUM(s.net_revenue) AS net_revenue
        FROM retail.fact_sales s
        JOIN retail.dim_branches b
            ON s.branch_key = b.branch_key
        GROUP BY b.branch_key, b.branch_name
        ORDER BY net_revenue;
    """)

    fig, ax = plt.subplots(figsize=(12, 10))
    ax.barh(df["branch_name"], df["net_revenue"])
    ax.set_title("Revenue by Branch", fontsize=15, weight="bold")
    ax.set_xlabel("Net Revenue")
    ax.grid(axis="x", alpha=0.3)
    save_chart(fig, "revenue_by_branch.png")


def category_margin_chart():
    df = fetch_data("""
        SELECT
            c.category_name,
            SUM(s.gross_profit) AS gross_profit,
            SUM(s.net_revenue) AS net_revenue,
            ROUND(
                100.0 * SUM(s.gross_profit) /
                NULLIF(SUM(s.net_revenue), 0),
                2
            ) AS gross_margin_percent
        FROM retail.fact_sales s
        JOIN retail.dim_products p
            ON s.product_key = p.product_key
        JOIN retail.dim_categories c
            ON p.category_key = c.category_key
        GROUP BY c.category_key, c.category_name
        ORDER BY gross_margin_percent;
    """)

    fig, ax = plt.subplots(figsize=(11, 7))
    ax.barh(
        df["category_name"],
        df["gross_margin_percent"]
    )
    ax.set_title("Gross Margin by Category",
                 fontsize=15, weight="bold")
    ax.set_xlabel("Gross Margin (%)")
    ax.grid(axis="x", alpha=0.3)
    save_chart(fig, "category_gross_margin.png")


def stockout_risk_chart():
    df = fetch_data("""
        SELECT
            inventory_status,
            COUNT(*) AS product_branch_count
        FROM retail.vw_inventory_status
        GROUP BY inventory_status
        ORDER BY inventory_status;
    """)

    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.bar(
        df["inventory_status"],
        df["product_branch_count"]
    )

    ax.set_title("Inventory Stockout Risk",
                 fontsize=15, weight="bold")
    ax.set_xlabel("Inventory Status")
    ax.set_ylabel("Product-Branch Combinations")
    ax.grid(axis="y", alpha=0.3)

    for bar in bars:
        height = bar.get_height()
        ax.annotate(
            f"{int(height):,}",
            (bar.get_x() + bar.get_width() / 2, height),
            ha="center",
            va="bottom"
        )

    save_chart(fig, "stockout_risk.png")


def generate_reports():
    print("=" * 60)
    print("RETAIL ANALYTICS - REPORT GENERATION")
    print("=" * 60)

    CHART_DIR.mkdir(parents=True, exist_ok=True)

    daily_revenue_chart()
    top_products_chart()
    branch_revenue_chart()
    category_margin_chart()
    stockout_risk_chart()

    print("-" * 60)
    print("All 5 charts generated successfully.")


if __name__ == "__main__":
    try:
        generate_reports()
    finally:
        engine.dispose()
