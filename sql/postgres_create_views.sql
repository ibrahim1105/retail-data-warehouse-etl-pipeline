DROP VIEW IF EXISTS analytics.vw_revenue_by_product;

CREATE VIEW analytics.vw_revenue_by_product AS
SELECT
    p.product_name,
    p.category,
    SUM(f.quantity) AS total_quantity_sold,
    ROUND(SUM(f.total_amount)::numeric, 2) AS total_revenue
FROM gold.fact_sales f
JOIN gold.dim_products p
    ON f.product_id = p.product_id
GROUP BY
    p.product_name,
    p.category;


DROP VIEW IF EXISTS analytics.vw_revenue_by_category;

CREATE VIEW analytics.vw_revenue_by_category AS
SELECT
    p.category,
    ROUND(SUM(f.total_amount)::numeric, 2) AS total_revenue
FROM gold.fact_sales f
JOIN gold.dim_products p
    ON f.product_id = p.product_id
GROUP BY
    p.category;


DROP VIEW IF EXISTS analytics.vw_revenue_by_store;

CREATE VIEW analytics.vw_revenue_by_store AS
SELECT
    s.store_name,
    s.city,
    ROUND(SUM(f.total_amount)::numeric, 2) AS total_revenue
FROM gold.fact_sales f
JOIN gold.dim_stores s
    ON f.store_id = s.store_id
GROUP BY
    s.store_name,
    s.city;


DROP VIEW IF EXISTS analytics.vw_top_customers;

CREATE VIEW analytics.vw_top_customers AS
SELECT
    c.customer_name,
    c.city,
    ROUND(SUM(f.total_amount)::numeric, 2) AS total_spent
FROM gold.fact_sales f
JOIN gold.dim_customers c
    ON f.customer_id = c.customer_id
GROUP BY
    c.customer_name,
    c.city;


DROP VIEW IF EXISTS analytics.vw_monthly_revenue;

CREATE VIEW analytics.vw_monthly_revenue AS
SELECT
    d.year,
    d.month,
    d.month_name,
    ROUND(SUM(f.total_amount)::numeric, 2) AS total_revenue
FROM gold.fact_sales f
JOIN gold.dim_dates d
    ON f.order_date = d.order_date
GROUP BY
    d.year,
    d.month,
    d.month_name;


DROP VIEW IF EXISTS analytics.vw_payment_method_revenue;

CREATE VIEW analytics.vw_payment_method_revenue AS
SELECT
    payment_method,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(SUM(total_amount)::numeric, 2) AS total_revenue
FROM gold.fact_sales
GROUP BY
    payment_method;


DROP VIEW IF EXISTS analytics.vw_total_revenue;

CREATE VIEW analytics.vw_total_revenue AS
SELECT
    ROUND(SUM(total_amount)::numeric, 2) AS total_revenue
FROM gold.fact_sales;


DROP VIEW IF EXISTS analytics.vw_average_order_value;

CREATE VIEW analytics.vw_average_order_value AS
SELECT
    ROUND(
        SUM(total_amount)::numeric / NULLIF(COUNT(DISTINCT order_id), 0),
        2
    ) AS average_order_value
FROM gold.fact_sales;


DROP VIEW IF EXISTS analytics.vw_gold_summary;

CREATE VIEW analytics.vw_gold_summary AS
SELECT
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(*) AS total_sales_rows,
    SUM(quantity) AS total_quantity_sold,
    ROUND(SUM(total_amount)::numeric, 2) AS total_revenue,
    ROUND(
        SUM(total_amount)::numeric / NULLIF(COUNT(DISTINCT order_id), 0),
        2
    ) AS average_order_value
FROM gold.fact_sales;


DROP VIEW IF EXISTS analytics.vw_reconciliation_summary;

CREATE VIEW analytics.vw_reconciliation_summary AS
SELECT
    'orders' AS entity_name,
    (SELECT COUNT(*) FROM bronze.stg_orders) AS bronze_count,
    (SELECT COUNT(*) FROM silver.valid_orders) AS silver_valid_count,
    (SELECT COUNT(*) FROM silver.rejected_orders) AS silver_rejected_count,
    (
        (SELECT COUNT(*) FROM silver.valid_orders)
        +
        (SELECT COUNT(*) FROM silver.rejected_orders)
    ) AS silver_total_count,
    CASE
        WHEN
            (SELECT COUNT(*) FROM bronze.stg_orders)
            =
            (
                (SELECT COUNT(*) FROM silver.valid_orders)
                +
                (SELECT COUNT(*) FROM silver.rejected_orders)
            )
        THEN 'PASS'
        ELSE 'FAIL'
    END AS reconciliation_status

UNION ALL

SELECT
    'order_items' AS entity_name,
    (SELECT COUNT(*) FROM bronze.stg_order_items) AS bronze_count,
    (SELECT COUNT(*) FROM silver.valid_order_items) AS silver_valid_count,
    (SELECT COUNT(*) FROM silver.rejected_order_items) AS silver_rejected_count,
    (
        (SELECT COUNT(*) FROM silver.valid_order_items)
        +
        (SELECT COUNT(*) FROM silver.rejected_order_items)
    ) AS silver_total_count,
    CASE
        WHEN
            (SELECT COUNT(*) FROM bronze.stg_order_items)
            =
            (
                (SELECT COUNT(*) FROM silver.valid_order_items)
                +
                (SELECT COUNT(*) FROM silver.rejected_order_items)
            )
        THEN 'PASS'
        ELSE 'FAIL'
    END AS reconciliation_status

UNION ALL

SELECT
    'silver_to_gold_sales' AS entity_name,
    (SELECT COUNT(*) FROM silver.valid_order_items) AS bronze_count,
    (SELECT COUNT(*) FROM gold.fact_sales) AS silver_valid_count,
    0 AS silver_rejected_count,
    (SELECT COUNT(*) FROM gold.fact_sales) AS silver_total_count,
    CASE
        WHEN
            (SELECT COUNT(*) FROM silver.valid_order_items)
            =
            (SELECT COUNT(*) FROM gold.fact_sales)
        THEN 'PASS'
        ELSE 'FAIL'
    END AS reconciliation_status;