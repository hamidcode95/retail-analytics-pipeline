# Retail Analytics Data Engineering Pipeline

An end-to-end retail analytics pipeline built with **Python, Pandas,
PostgreSQL, SQLAlchemy, Docker, and SQL**.

The project transforms raw retail transaction data into clean,
normalized, validated, and analytics-ready datasets. It loads the data
into PostgreSQL, provides SQL-based business analytics, and generates
visual reports.

## Project Highlights

-   Extracts and profiles raw retail transaction data.
-   Cleans and standardizes inconsistent records.
-   Builds dimension and fact tables.
-   Loads normalized data into PostgreSQL.
-   Runs automated data quality checks.
-   Provides analytical SQL views and business queries.
-   Generates charts and a management summary report.

## Technology Stack

  Technology       Purpose
  ---------------- --------------------------------------
  Python           Pipeline development
  Pandas           Data cleaning and transformation
  PostgreSQL       Relational analytical database
  SQLAlchemy       Database connectivity and loading
  SQL              Schema design and analytical queries
  Docker Compose   PostgreSQL container
  Matplotlib       Data visualization
  Git and GitHub   Version control

## Pipeline Architecture

``` text
Raw Retail Data
      |
      v
Extraction and Profiling
      |
      v
Cleaning and Transformation
      |
      v
Normalization
      |
      v
Data Quality Validation
      |
      v
PostgreSQL Loading
      |
      v
SQL Analytical Views
      |
      v
Business Analysis and Reporting
      |
      v
Charts and Summary Report
```

## Dataset Overview

The processed datasets contain:

  Dataset                 Records
  --------------------- ---------
  Customers                50,000
  Products                    500
  Categories                   20
  Branches                     40
  Sales transactions      997,336
  Inventory snapshots     952,381

Invalid records are separated into rejected-record files for inspection
rather than being silently discarded.

## Database Design

The PostgreSQL database uses the `retail` schema and contains six core
tables.

**Dimension tables** - `dim_customers` - `dim_products` -
`dim_categories` - `dim_branches`

**Fact tables** - `fact_sales` - `fact_inventory_snapshot`

The schema uses primary keys, foreign keys, check constraints, and
indexes to support data integrity and analytical queries.

## Data Quality

The automated validation module checks:

-   Required columns and missing values
-   Primary-key uniqueness
-   Foreign-key integrity
-   Duplicate inventory snapshot keys
-   Valid quantities, costs, prices, and discounts
-   Financial calculation consistency
-   Inventory quantity constraints

Latest recorded validation result:

-   **50 checks passed**
-   **0 checks failed**

## Business Analytics

The SQL layer includes analytical views for:

-   Daily and monthly sales
-   Product performance
-   Branch performance
-   Customer performance
-   Inventory status

### Key Results

  Metric                           Result
  -------------------- ------------------
  Sales transactions              997,336
  Units sold                    3,212,381
  Gross revenue          1,253,393,714.77
  Total discounts          117,368,566.98
  Net revenue            1,136,025,219.23
  Gross profit             495,947,307.56
  Profit margin                    43.66%

*Note: Monetary values are shown in the dataset's original units.*

### Inventory Status

The latest inventory analysis identified:

-   18,116 healthy product-branch combinations
-   1,838 combinations requiring reorder
-   46 out-of-stock combinations

## Visual Reports

The reporting module generates five charts.

### Daily Revenue

![Daily Revenue](reports/charts/daily_revenue.png)

### Top 10 Products

![Top 10 Products](reports/charts/top_10_products.png)

### Revenue by Branch

![Revenue by Branch](reports/charts/revenue_by_branch.png)

### Gross Margin by Category

![Gross Margin by Category](reports/charts/category_gross_margin.png)

### Inventory Stockout Risk

![Inventory Stockout Risk](reports/charts/stockout_risk.png)

The detailed management summary is available in
[`reports/summary_report.md`](reports/summary_report.md).

## Project Structure

``` text
retail-analytics-pipeline/
├── data/
│   ├── raw/
│   └── processed/
├── reports/
│   ├── charts/
│   └── summary_report.md
├── sql/
│   ├── 01_create_schema.sql
│   ├── 02_create_analytics_views.sql
│   └── 03_analysis_queries.sql
├── src/
│   ├── config.py
│   ├── extract.py
│   ├── transform.py
│   ├── normalize.py
│   ├── check_normalized.py
│   ├── quality.py
│   ├── load.py
│   └── reports.py
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── README.md
```

## Setup

### 1. Clone the repository

``` bash
git clone https://github.com/hamidcode95/retail-analytics-pipeline.git
cd retail-analytics-pipeline
```

### 2. Create and activate a virtual environment

``` bash
python -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

``` bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

``` env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=retail_analytics
DB_USER=retail_user
DB_PASSWORD=your_password
```

Use your own database password. Do not commit `.env` to Git.

### 5. Start PostgreSQL

``` bash
docker compose up -d
```

### 6. Create the database schema and analytical views

Run the SQL scripts in order:

``` bash
docker exec -i retail_postgres psql -U retail_user -d retail_analytics < sql/01_create_schema.sql
docker exec -i retail_postgres psql -U retail_user -d retail_analytics < sql/02_create_analytics_views.sql
```

### 7. Add the source dataset

Place the source CSV at:

`data/raw/retail_transactions_denormalized.csv`

The raw and processed datasets are intentionally excluded from Git. You
must provide the source dataset locally before running the pipeline.

### 8. Run the current pipeline modules

Run the modules from the project root, in this order:

``` bash
python -m src.extract
python -m src.transform
python -m src.normalize
python -m src.quality
python -m src.load
python -m src.reports
```

The reporting module writes the generated charts and summary outputs to
`reports/`.

## Future Improvements

-   One-command pipeline orchestration
-   Containerized Python pipeline execution
-   Scheduled runs and monitoring
-   Incremental data loading
-   Centralized logging and failure recovery
-   Expanded analytics and automated tests

## Author

**Hamidreza Khabazi**

GitHub: [@hamidcode95](https://github.com/hamidcode95)

------------------------------------------------------------------------

*Developed as a practical Data Engineering portfolio project.*
