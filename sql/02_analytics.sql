USE retail_etl;

-- 1. Revenue & Order Performance by Region
SELECT 
    store_region,
    COUNT(order_id) AS total_orders,
    SUM(quantity) AS total_units_sold,
    ROUND(SUM(gross_revenue), 2) AS total_gross_revenue,
    ROUND(SUM(net_revenue), 2) AS total_net_revenue,
    ROUND(AVG(net_revenue), 2) AS avg_order_value
FROM fact_sales
GROUP BY store_region
ORDER BY total_net_revenue DESC;

-- 2. Top-Performing Product Category per Region (Window Function: RANK)
WITH category_sales AS (
    SELECT 
        store_region,
        product_category,
        SUM(net_revenue) AS category_revenue,
        RANK() OVER (PARTITION BY store_region ORDER BY SUM(net_revenue) DESC) AS sales_rank
    FROM fact_sales
    GROUP BY store_region, product_category
)
SELECT 
    store_region,
    product_category AS top_category,
    ROUND(category_revenue, 2) AS net_revenue
FROM category_sales
WHERE sales_rank = 1;

-- 3. Daily Revenue & 7-Day Rolling Average (Window Function: ROWS BETWEEN)
WITH daily_totals AS (
    SELECT 
        order_date,
        ROUND(SUM(net_revenue), 2) AS daily_revenue
    FROM fact_sales
    GROUP BY order_date
)
SELECT 
    order_date,
    daily_revenue,
    ROUND(AVG(daily_revenue) OVER (
        ORDER BY order_date 
        ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
    ), 2) AS rolling_7day_avg
FROM daily_totals
ORDER BY order_date;