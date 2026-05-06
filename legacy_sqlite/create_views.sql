DROP VIEW IF EXISTS vw_revenue_by_product;

CREATE VIEW vw_revenue_by_product AS
SELECT
    p.product_name,
    p.category,
    SUM(f.quantity) AS total_quantity_sold,
    SUM(f.total_amount) AS total_revenue
FROM fact_sales f
JOIN dim_products p
    ON f.product_id = p.product_id
GROUP BY
    p.product_name,
    p.category;


DROP VIEW IF EXISTS vw_revenue_by_category;

CREATE VIEW vw_revenue_by_category AS
SELECT
    p.category,
    SUM(f.total_amount) AS total_revenue
FROM fact_sales f
JOIN dim_products p
    ON f.product_id = p.product_id
GROUP BY
    p.category;


DROP VIEW IF EXISTS vw_revenue_by_store;

CREATE VIEW vw_revenue_by_store AS
SELECT
    s.store_name,
    s.city,
    SUM(f.total_amount) AS total_revenue
FROM fact_sales f
JOIN dim_stores s
    ON f.store_id = s.store_id
GROUP BY
    s.store_name,
    s.city;


DROP VIEW IF EXISTS vw_top_customers;

CREATE VIEW vw_top_customers AS
SELECT
    c.customer_name,
    c.city,
    SUM(f.total_amount) AS total_spent
FROM fact_sales f
JOIN dim_customers c
    ON f.customer_id = c.customer_id
GROUP BY
    c.customer_name,
    c.city;


DROP VIEW IF EXISTS vw_monthly_revenue;

CREATE VIEW vw_monthly_revenue AS
SELECT
    d.year,
    d.month,
    d.month_name,
    SUM(f.total_amount) AS total_revenue
FROM fact_sales f
JOIN dim_dates d
    ON f.order_date = d.order_date
GROUP BY
    d.year,
    d.month,
    d.month_name;


DROP VIEW IF EXISTS vw_payment_method_revenue;

CREATE VIEW vw_payment_method_revenue AS
SELECT
    payment_method,
    COUNT(DISTINCT order_id) AS total_orders,
    SUM(total_amount) AS total_revenue
FROM fact_sales
GROUP BY
    payment_method;


DROP VIEW IF EXISTS vw_reconciliation_summary;

CREATE VIEW vw_reconciliation_summary AS
SELECT
    'orders' AS entity_name,
    (SELECT COUNT(*) FROM stg_orders) AS bronze_count,
    (SELECT COUNT(*) FROM valid_orders) AS silver_valid_count,
    (SELECT COUNT(*) FROM rejected_orders) AS silver_rejected_count,
    (
        (SELECT COUNT(*) FROM valid_orders)
        +
        (SELECT COUNT(*) FROM rejected_orders)
    ) AS silver_total_count,
    CASE
        WHEN
            (SELECT COUNT(*) FROM stg_orders)
            =
            (
                (SELECT COUNT(*) FROM valid_orders)
                +
                (SELECT COUNT(*) FROM rejected_orders)
            )
        THEN 'PASS'
        ELSE 'FAIL'
    END AS reconciliation_status

UNION ALL

SELECT
    'order_items' AS entity_name,
    (SELECT COUNT(*) FROM stg_order_items) AS bronze_count,
    (SELECT COUNT(*) FROM valid_order_items) AS silver_valid_count,
    (SELECT COUNT(*) FROM rejected_order_items) AS silver_rejected_count,
    (
        (SELECT COUNT(*) FROM valid_order_items)
        +
        (SELECT COUNT(*) FROM rejected_order_items)
    ) AS silver_total_count,
    CASE
        WHEN
            (SELECT COUNT(*) FROM stg_order_items)
            =
            (
                (SELECT COUNT(*) FROM valid_order_items)
                +
                (SELECT COUNT(*) FROM rejected_order_items)
            )
        THEN 'PASS'
        ELSE 'FAIL'
    END AS reconciliation_status;


DROP VIEW IF EXISTS vw_gold_summary;

CREATE VIEW vw_gold_summary AS
SELECT
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(*) AS total_sales_rows,
    SUM(quantity) AS total_quantity_sold,
    SUM(total_amount) AS total_revenue,
    ROUND(SUM(total_amount) / COUNT(DISTINCT order_id), 2) AS average_order_value
FROM fact_sales;