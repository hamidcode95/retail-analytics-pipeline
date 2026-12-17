-- =====================================================
-- Retail Analytics Data Warehouse
-- Schema Definition
-- =====================================================

CREATE SCHEMA IF NOT EXISTS retail;

-- =====================================================
-- Dimension Tables
-- =====================================================

CREATE TABLE IF NOT EXISTS retail.dim_categories (
    category_key INTEGER PRIMARY KEY,
    category_name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS retail.dim_customers (
    customer_key INTEGER PRIMARY KEY,
    customer_id VARCHAR(20) NOT NULL UNIQUE,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    email TEXT,
    phone VARCHAR(20),
    city TEXT NOT NULL,
    signup_date DATE NOT NULL
);

CREATE TABLE IF NOT EXISTS retail.dim_branches (
    branch_key INTEGER PRIMARY KEY,
    branch_id VARCHAR(20) NOT NULL UNIQUE,
    branch_name TEXT NOT NULL,
    branch_city TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS retail.dim_products (
    product_key INTEGER PRIMARY KEY,
    product_id VARCHAR(20) NOT NULL UNIQUE,
    product_name TEXT NOT NULL,
    unit_cost NUMERIC(18,3) NOT NULL CHECK (unit_cost > 0),
    unit_price NUMERIC(18,3) NOT NULL CHECK (unit_price > 0),
    category_key INTEGER NOT NULL,

    CONSTRAINT fk_products_category
        FOREIGN KEY (category_key)
        REFERENCES retail.dim_categories(category_key)
);

-- =====================================================
-- Fact Tables
-- =====================================================

CREATE TABLE IF NOT EXISTS retail.fact_sales (
    sale_id VARCHAR(20) PRIMARY KEY,
    sale_date DATE NOT NULL,

    customer_key INTEGER NOT NULL,
    product_key INTEGER NOT NULL,
    branch_key INTEGER NOT NULL,

    quantity INTEGER NOT NULL CHECK (quantity > 0),

    unit_cost NUMERIC(18,3) NOT NULL CHECK (unit_cost > 0),
    unit_price NUMERIC(18,3) NOT NULL CHECK (unit_price > 0),

    discount_percent NUMERIC(5,2) NOT NULL
        CHECK (discount_percent BETWEEN 0 AND 100),

    gross_revenue NUMERIC(18,3) NOT NULL,
    discount_amount NUMERIC(18,3) NOT NULL,
    net_revenue NUMERIC(18,3) NOT NULL,
    gross_profit NUMERIC(18,3) NOT NULL,
    margin_percent NUMERIC(12,6),

    payment_method VARCHAR(20) NOT NULL,
    sales_channel VARCHAR(20) NOT NULL,

    CONSTRAINT fk_sales_customer
        FOREIGN KEY (customer_key)
        REFERENCES retail.dim_customers(customer_key),

    CONSTRAINT fk_sales_product
        FOREIGN KEY (product_key)
        REFERENCES retail.dim_products(product_key),

    CONSTRAINT fk_sales_branch
        FOREIGN KEY (branch_key)
        REFERENCES retail.dim_branches(branch_key)
);

CREATE TABLE IF NOT EXISTS retail.fact_inventory_snapshot (
    product_key INTEGER NOT NULL,
    branch_key INTEGER NOT NULL,
    inventory_snapshot_date DATE NOT NULL,

    stock_quantity INTEGER NOT NULL CHECK (stock_quantity >= 0),
    reorder_level INTEGER NOT NULL CHECK (reorder_level >= 0),

    CONSTRAINT pk_inventory_snapshot
        PRIMARY KEY (
            product_key,
            branch_key,
            inventory_snapshot_date
        ),

    CONSTRAINT fk_inventory_product
        FOREIGN KEY (product_key)
        REFERENCES retail.dim_products(product_key),

    CONSTRAINT fk_inventory_branch
        FOREIGN KEY (branch_key)
        REFERENCES retail.dim_branches(branch_key)
);

-- =====================================================
-- Indexes for analytical queries
-- =====================================================

CREATE INDEX IF NOT EXISTS idx_sales_date
    ON retail.fact_sales(sale_date);

CREATE INDEX IF NOT EXISTS idx_sales_customer
    ON retail.fact_sales(customer_key);

CREATE INDEX IF NOT EXISTS idx_sales_product
    ON retail.fact_sales(product_key);

CREATE INDEX IF NOT EXISTS idx_sales_branch
    ON retail.fact_sales(branch_key);

CREATE INDEX IF NOT EXISTS idx_inventory_date
    ON retail.fact_inventory_snapshot(inventory_snapshot_date);

