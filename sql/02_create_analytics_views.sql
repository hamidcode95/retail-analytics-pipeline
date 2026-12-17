-- =========================================================
-- RETAIL ANALYTICS
-- ANALYTICAL VIEWS
-- =========================================================

-- 1. Detailed sales view
CREATE OR REPLACE VIEW retail.vw_sales_detail AS
SELECT
    s.sale_id,
    s.sale_date,
    s.customer_key,
    c.customer_id,
    CONCAT(c.first_name, ' ', c.last_name) AS customer_name,
    c.city AS customer_city,
    s.product_key,
    p.product_id,
    p.product_name,
    cat.category_name,
    s.branch_key,
    b.branch_id,
    b.branch_name,
    b.branch_city,
    s.quantity,
    s.unit_cost,
    s.unit_price,
    s.discount_percent,
    s.gross_revenue,
    s.discount_amount,
    s.net_revenue,
    s.gross_profit,
    s.margin_percent,
    s.payment_method,
    s.sales_channel
FROM retail.fact_sales s
JOIN retail.dim_customers c
    ON s.customer_key = c.customer_key
JOIN retail.dim_products p
    ON s.product_key = p.product_key
JOIN retail.dim_categories cat
    ON p.category_key = cat.category_key
JOIN retail.dim_branches b
    ON s.branch_key = b.branch_key;


-- 2. Daily sales summary
CREATE OR REPLACE VIEW retail.vw_daily_sales AS
SELECT
    sale_date,
    COUNT(*) AS total_transactions,
    SUM(quantity) AS units_sold,
    SUM(gross_revenue) AS gross_revenue,
    SUM(discount_amount) AS total_discount,
    SUM(net_revenue) AS net_revenue,
    SUM(gross_profit) AS gross_profit,
    ROUND(
        SUM(net_revenue) / NULLIF(COUNT(*), 0),
        2
    ) AS average_order_value,
    ROUND(
        SUM(gross_profit) / NULLIF(SUM(net_revenue), 0) * 100,
        2
    ) AS profit_margin_percent
FROM retail.fact_sales
GROUP BY sale_date;


-- 3. Monthly sales summary
CREATE OR REPLACE VIEW retail.vw_monthly_sales AS
SELECT
    DATE_TRUNC('month', sale_date)::DATE AS sales_month,
    COUNT(*) AS total_transactions,
    SUM(quantity) AS units_sold,
    SUM(gross_revenue) AS gross_revenue,
    SUM(discount_amount) AS total_discount,
    SUM(net_revenue) AS net_revenue,
    SUM(gross_profit) AS gross_profit,
    ROUND(
        SUM(net_revenue) / NULLIF(COUNT(*), 0),
        2
    ) AS average_order_value,
    ROUND(
        SUM(gross_profit) / NULLIF(SUM(net_revenue), 0) * 100,
        2
    ) AS profit_margin_percent
FROM retail.fact_sales
GROUP BY DATE_TRUNC('month', sale_date)::DATE;


-- 4. Product performance
CREATE OR REPLACE VIEW retail.vw_product_performance AS
SELECT
    p.product_key,
    p.product_id,
    p.product_name,
    cat.category_name,
    p.unit_cost,
    p.unit_price,
    COUNT(s.sale_id) AS total_transactions,
    SUM(s.quantity) AS units_sold,
    SUM(s.gross_revenue) AS gross_revenue,
    SUM(s.discount_amount) AS total_discount,
    SUM(s.net_revenue) AS net_revenue,
    SUM(s.gross_profit) AS gross_profit,
    ROUND(
        SUM(s.gross_profit) / NULLIF(SUM(s.net_revenue), 0) * 100,
        2
    ) AS profit_margin_percent
FROM retail.dim_products p
JOIN retail.dim_categories cat
    ON p.category_key = cat.category_key
LEFT JOIN retail.fact_sales s
    ON p.product_key = s.product_key
GROUP BY
    p.product_key,
    p.product_id,
    p.product_name,
    cat.category_name,
    p.unit_cost,
    p.unit_price;


-- 5. Branch performance
CREATE OR REPLACE VIEW retail.vw_branch_performance AS
SELECT
    b.branch_key,
    b.branch_id,
    b.branch_name,
    b.branch_city,
    COUNT(s.sale_id) AS total_transactions,
    COALESCE(SUM(s.quantity), 0) AS units_sold,
    COALESCE(SUM(s.gross_revenue), 0) AS gross_revenue,
    COALESCE(SUM(s.discount_amount), 0) AS total_discount,
    COALESCE(SUM(s.net_revenue), 0) AS net_revenue,
    COALESCE(SUM(s.gross_profit), 0) AS gross_profit,
    ROUND(
        COALESCE(SUM(s.gross_profit), 0)
        / NULLIF(SUM(s.net_revenue), 0) * 100,
        2
    ) AS profit_margin_percent
FROM retail.dim_branches b
LEFT JOIN retail.fact_sales s
    ON b.branch_key = s.branch_key
GROUP BY
    b.branch_key,
    b.branch_id,
    b.branch_name,
    b.branch_city;


-- 6. Customer performance
CREATE OR REPLACE VIEW retail.vw_customer_performance AS
SELECT
    c.customer_key,
    c.customer_id,
    CONCAT(c.first_name, ' ', c.last_name) AS customer_name,
    c.city,
    c.signup_date,
    COUNT(s.sale_id) AS total_transactions,
    COALESCE(SUM(s.quantity), 0) AS units_purchased,
    COALESCE(SUM(s.net_revenue), 0) AS total_spent,
    COALESCE(SUM(s.gross_profit), 0) AS total_profit,
    ROUND(
        SUM(s.net_revenue) / NULLIF(COUNT(s.sale_id), 0),
        2
    ) AS average_order_value
FROM retail.dim_customers c
LEFT JOIN retail.fact_sales s
    ON c.customer_key = s.customer_key
GROUP BY
    c.customer_key,
    c.customer_id,
    c.first_name,
    c.last_name,
    c.city,
    c.signup_date;


-- 7. Latest inventory status per product and branch
CREATE OR REPLACE VIEW retail.vw_inventory_status AS
WITH latest_inventory AS (
    SELECT DISTINCT ON (product_key, branch_key)
        product_key,
        branch_key,
        inventory_snapshot_date,
        stock_quantity,
        reorder_level
    FROM retail.fact_inventory_snapshot
    ORDER BY
        product_key,
        branch_key,
        inventory_snapshot_date DESC
)
SELECT
    li.product_key,
    p.product_id,
    p.product_name,
    cat.category_name,
    li.branch_key,
    b.branch_name,
    b.branch_city,
    li.inventory_snapshot_date,
    li.stock_quantity,
    li.reorder_level,
    CASE
        WHEN li.stock_quantity = 0 THEN 'OUT_OF_STOCK'
        WHEN li.stock_quantity <= li.reorder_level THEN 'REORDER'
        ELSE 'HEALTHY'
    END AS inventory_status
FROM latest_inventory li
JOIN retail.dim_products p
    ON li.product_key = p.product_key
JOIN retail.dim_categories cat
    ON p.category_key = cat.category_key
JOIN retail.dim_branches b
    ON li.branch_key = b.branch_key;
