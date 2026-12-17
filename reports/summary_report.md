# Retail Analytics — Executive Summary

## 1. Project Overview

This project analyzes a retail dataset covering January 2023 to December 2025.

The pipeline includes data extraction, cleaning, transformation, normalization, PostgreSQL loading, data quality validation, SQL analytics, and automated reporting.

### Database Overview

| Metric | Records |
|---|---:|
| Categories | 20 |
| Customers | 50,000 |
| Branches | 40 |
| Products | 500 |
| Sales transactions | 997,336 |
| Inventory snapshots | 952,381 |
| **Total loaded records** | **2,000,277** |

All 50 data quality checks passed.

## 2. Overall Sales Performance

| KPI | Value |
|---|---:|
| Total Transactions | 997,336 |
| Units Sold | 3,212,381 |
| Gross Revenue | 1,253,393,714.77 |
| Total Discounts | 117,368,566.98 |
| Net Revenue | 1,136,025,219.23 |
| Gross Profit | 495,947,307.56 |
| Profit Margin | 43.66% |

Net revenue represents revenue after discounts. Gross profit is calculated after product costs.

## 3. Sales Trends

The highest-revenue month was May 2023, with net revenue of 32.61 million.

A recurring seasonal pattern appears in the data: February revenue declined in each of the three years, followed by a rebound in March.

The highest-performing day was March 10, 2023, with approximately 1.21 million in net revenue.

![Daily Revenue](charts/daily_revenue.png)

**Business Insight:** Monthly and daily fluctuations suggest that sales planning should account for recurring seasonal patterns. Further analysis is needed before attributing these changes to specific causes.

## 4. Product Performance

The top product by net revenue was **Smart Shirt 246**, generating approximately 6.05 million in net revenue and 3.57 million in gross profit.

**Basic Headphones 207** achieved a gross margin of 60.33%, ranking among the strongest products by profitability.

![Top 10 Products](charts/top_10_products.png)

**Business Insight:** Product ranking should consider both revenue and profitability. High-revenue products are not necessarily the products with the highest margins.

## 5. Branch Performance

The best-performing branch by net revenue was **North Branch 31 (Tehran)**:

- Net Revenue: 28.88 million
- Gross Profit: 12.64 million
- Profit Margin: 43.77%

Revenue differences between the highest- and lowest-performing branches were relatively modest.

![Revenue by Branch](charts/revenue_by_branch.png)

**Business Insight:** Branch-level performance is relatively consistent. Operational efficiency, customer experience, and local demand may be useful areas for further investigation.

## 6. Category Performance

The **Toys** category led the dataset in both net revenue and gross profit.

| Category | Net Revenue | Gross Margin |
|---|---:|---:|
| Toys | 81.73M | 49.79% |
| Sports | 69.37M | 48.03% |
| Pets | 66.55M | 47.57% |
| Beauty | 65.51M | 44.67% |
| Electronics | 63.35M | 41.64% |
| Grocery | 54.85M | 47.62% |

Jewelry recorded the lowest category gross margin at 36.81%.

![Category Gross Margin](charts/category_gross_margin.png)

**Business Insight:** The Jewelry category deserves further investigation into pricing, procurement costs, and discount policies.

## 7. Sales Channels and Payment Methods

### Sales Channels

| Channel | Transactions | Net Revenue |
|---|---:|---:|
| Online | 324,115 | 369.47M |
| Mobile | 273,820 | 311.63M |
| Partner | 249,849 | 284.49M |
| Store | 149,552 | 170.43M |

Online was the largest channel by revenue, while Store was the smallest.

Gross profit margins were broadly similar across channels, suggesting that revenue differences were primarily associated with sales volume.

### Payment Methods

Card and online payments together represented approximately two-thirds of all transactions.

Average transaction values were similar across payment methods.

## 8. Discount Analysis

Average net revenue per transaction declined as discount levels increased.

| Discount Group | Transactions | Average Net Revenue |
|---|---:|---:|
| No Discount | 374,218 | 1,257.05 |
| 1–5% | 124,316 | 1,195.71 |
| 6–10% | 125,035 | 1,131.56 |
| 11–15% | 124,950 | 1,069.58 |
| 16–20% | 124,527 | 999.62 |
| 21–25% | 124,290 | 944.25 |

**Business Insight:** Higher discount groups are associated with lower average transaction revenue. This relationship is descriptive and does not establish that discounts alone caused the difference.

## 9. Customer Segmentation

| Segment | Customers | Revenue Share |
|---|---:|---:|
| High Frequency | 26,222 | 61.36% |
| Medium Frequency | 23,553 | 38.45% |
| Low Frequency | 225 | 0.19% |

High-frequency customers represented approximately 52.44% of customers and generated 61.36% of total revenue.

**Business Insight:** Customer retention initiatives focused on high-frequency customers may help protect a substantial share of revenue. Low-frequency customers may be candidates for targeted re-engagement campaigns.

## 10. Inventory Risk

The inventory status analysis covers 20,000 product-branch combinations.

| Inventory Status | Combinations | Share |
|---|---:|---:|
| Healthy | 18,116 | 90.58% |
| Reorder | 1,838 | 9.19% |
| Out of Stock | 46 | 0.23% |

![Inventory Risk](charts/stockout_risk.png)

**Business Insight:** 1,884 product-branch combinations require attention because they are either at reorder level or out of stock. Inventory replenishment should prioritize out-of-stock items and high-demand products with low stock.

## 11. Data Quality and Pipeline Results

- Raw data was cleaned and standardized.
- Dimension and fact tables were created.
- Referential integrity and business rules were validated.
- 50 data quality checks passed.
- 997,336 sales records and 952,381 inventory snapshots were loaded into PostgreSQL.
- Rejected records were retained separately for inspection.
- Five analytical charts were generated automatically.

## 12. Limitations and Further Work

- Revenue figures have not been adjusted for inflation.
- The dataset does not establish the causes of observed sales patterns.
- Discount comparisons may be affected by product and customer mix.
- Inventory analysis uses the latest available snapshot per product and branch.
- Further work could include forecasting, customer lifetime value, replenishment optimization, and automated dashboarding.

## Conclusion

The project demonstrates an end-to-end retail analytics pipeline, from raw transaction data to a normalized PostgreSQL database and business-focused analytical reporting.

It combines Python, Pandas, SQL, PostgreSQL, SQLAlchemy, Docker, data quality validation, and automated visualization.
