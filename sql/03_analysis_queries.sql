
-- =========================================================
-- RETAIL ANALYTICS
-- BUSINESS ANALYSIS QUERIES
-- =========================================================


-- 1. Overall business performance
SELECT
    COUNT(*) AS total_transactions,
    SUM(quantity) AS total_units_sold,
    ROUND(SUM(gross_revenue), 2) AS gross_revenue,
    ROUND(SUM(discount_amount), 2) AS total_discount,
    ROUND(SUM(net_revenue), 2) AS net_revenue,
    ROUND(SUM(gross_profit), 2) AS gross_profit,
    ROUND(
        SUM(gross_profit) / NULLIF(SUM(net_revenue), 0) * 100,
        2
    ) AS profit_margin_percent
FROM retail.fact_sales;


-- 2. Monthly revenue ranking
SELECT
    sales_month,
    total_transactions,
    units_sold,
    ROUND(net_revenue, 2) AS net_revenue,
    ROUND(gross_profit, 2) AS gross_profit,
    profit_margin_percent
FROM retail.vw_monthly_sales
ORDER BY net_revenue DESC;


-- 3. Top 10 products by net revenue
SELECT
    product_id,
    product_name,
    category_name,
    total_transactions,
    units_sold,
    ROUND(net_revenue, 2) AS net_revenue,
    ROUND(gross_profit, 2) AS gross_profit,
    profit_margin_percent
FROM retail.vw_product_performance
ORDER BY net_revenue DESC
LIMIT 10;


-- 4. Top 10 products by gross profit
SELECT
    product_id,
    product_name,
    category_name,
    ROUND(gross_profit, 2) AS gross_profit,
    profit_margin_percent
FROM retail.vw_product_performance
ORDER BY gross_profit DESC
LIMIT 10;


-- 5. Branch performance ranking
SELECT
    branch_id,
    branch_name,
    branch_city,
    total_transactions,
    units_sold,
    ROUND(net_revenue, 2) AS net_revenue,
    ROUND(gross_profit, 2) AS gross_profit,
    profit_margin_percent
FROM retail.vw_branch_performance
ORDER BY net_revenue DESC;


-- 6. Top 20 customers by total spending
SELECT
    customer_id,
    customer_name,
    city,
    total_transactions,
    units_purchased,
    ROUND(total_spent, 2) AS total_spent,
    ROUND(total_profit, 2) AS total_profit
FROM retail.vw_customer_performance
ORDER BY total_spent DESC
LIMIT 20;


-- 7. Sales performance by category
SELECT
    category_name,
    COUNT(*) AS total_transactions,
    SUM(quantity) AS units_sold,
    ROUND(SUM(net_revenue), 2) AS net_revenue,
    ROUND(SUM(gross_profit), 2) AS gross_profit,
    ROUND(
        SUM(gross_profit) / NULLIF(SUM(net_revenue), 0) * 100,
        2
    ) AS profit_margin_percent
FROM retail.vw_sales_detail
GROUP BY category_name
ORDER BY net_revenue DESC;


-- 8. Sales performance by payment method
SELECT
    payment_method,
    COUNT(*) AS total_transactions,
    ROUND(SUM(net_revenue), 2) AS net_revenue,
    ROUND(
        SUM(net_revenue) / NULLIF(COUNT(*), 0),
        2
    ) AS average_transaction_value
FROM retail.fact_sales
GROUP BY payment_method
ORDER BY net_revenue DESC;


-- 9. Sales performance by sales channel
SELECT
    sales_channel,
    COUNT(*) AS total_transactions,
    SUM(quantity) AS units_sold,
    ROUND(SUM(net_revenue), 2) AS net_revenue,
    ROUND(SUM(gross_profit), 2) AS gross_profit
FROM retail.fact_sales
GROUP BY sales_channel
ORDER BY net_revenue DESC;


-- 10. Inventory alerts
SELECT
    product_id,
    product_name,
    category_name,
    branch_name,
    branch_city,
    stock_quantity,
    reorder_level,
    inventory_status
FROM retail.vw_inventory_status
WHERE inventory_status IN ('REORDER', 'OUT_OF_STOCK')
ORDER BY
    CASE inventory_status
        WHEN 'OUT_OF_STOCK' THEN 1
        WHEN 'REORDER' THEN 2
        ELSE 3
    END,
    stock_quantity ASC;


-- 11. Daily sales trend
SELECT
    sale_date,
    total_transactions,
    units_sold,
    ROUND(net_revenue, 2) AS net_revenue,
    ROUND(gross_profit, 2) AS gross_profit
FROM retail.vw_daily_sales
ORDER BY sale_date;


-- 12. Best and worst sales days
(
    SELECT
        'BEST_DAY' AS performance,
        sale_date,
        total_transactions,
        ROUND(net_revenue, 2) AS net_revenue
    FROM retail.vw_daily_sales
    ORDER BY net_revenue DESC
    LIMIT 5
)

UNION ALL

(
    SELECT
        'WORST_DAY' AS performance,
        sale_date,
        total_transactions,
        ROUND(net_revenue, 2) AS net_revenue
    FROM retail.vw_daily_sales
    ORDER BY net_revenue ASC
    LIMIT 5
)

ORDER BY performance, net_revenue DESC;


-- 13. Discount impact analysis
SELECT
    CASE
        WHEN discount_percent = 0 THEN 'No Discount'
        WHEN discount_percent <= 5 THEN '1-5%'
        WHEN discount_percent <= 10 THEN '6-10%'
        WHEN discount_percent <= 15 THEN '11-15%'
        WHEN discount_percent <= 20 THEN '16-20%'
        ELSE '21-25%'
    END AS discount_group,
    COUNT(*) AS total_transactions,
    ROUND(AVG(net_revenue), 2) AS average_net_revenue,
    ROUND(SUM(net_revenue), 2) AS total_net_revenue,
    ROUND(SUM(gross_profit), 2) AS total_gross_profit
FROM retail.fact_sales
GROUP BY discount_group
ORDER BY MIN(discount_percent);


-- 14. Monthly revenue growth
WITH monthly_revenue AS (
    SELECT
        sales_month,
        net_revenue,
        LAG(net_revenue) OVER (
            ORDER BY sales_month
        ) AS previous_month_revenue
    FROM retail.vw_monthly_sales
)
SELECT
    sales_month,
    ROUND(net_revenue, 2) AS net_revenue,
    ROUND(previous_month_revenue, 2) AS previous_month_revenue,
    ROUND(
        (net_revenue - previous_month_revenue)
        / NULLIF(previous_month_revenue, 0) * 100,
        2
    ) AS revenue_growth_percent
FROM monthly_revenue
ORDER BY sales_month;


-- 15. Customer purchase frequency segmentation
SELECT
    CASE
        WHEN total_transactions >= 20 THEN 'High Frequency'
        WHEN total_transactions >= 10 THEN 'Medium Frequency'
        ELSE 'Low Frequency'
    END AS customer_segment,
    COUNT(*) AS customer_count,
    ROUND(AVG(total_spent), 2) AS average_customer_spending,
    ROUND(SUM(total_spent), 2) AS segment_revenue
FROM retail.vw_customer_performance
GROUP BY customer_segment
ORDER BY average_customer_spending DESC;
