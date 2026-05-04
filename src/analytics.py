import logging
import pandas as pd

from config import PROCESSED_DATA_DIR, ANALYTICS_OUTPUT_FILES


def run_query(conn, query_name, query, output_file_name):
    """
    Run a SQL query, log the result, and save it as a CSV file.
    """

    logging.info(f"Running analytics query: {query_name}")

    result = pd.read_sql_query(query, conn)

    logging.info(f"Query result for {query_name}:")
    logging.info("\n" + result.to_string(index=False))

    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)

    output_file_path = PROCESSED_DATA_DIR / output_file_name

    result.to_csv(output_file_path, index=False)

    logging.info(f"Saved analytics output to: {output_file_path}")

    return result


def run_analytics(conn):
    """
    Run business analytics queries on the warehouse tables
    and save results as CSV files.
    """

    logging.info("Starting analytics layer.")

    total_revenue_query = """
    SELECT
        SUM(total_amount) AS total_revenue
    FROM fact_sales;
    """

    run_query(
        conn,
        "Total Revenue",
        total_revenue_query,
        ANALYTICS_OUTPUT_FILES["total_revenue"]
    )

    revenue_by_product_query = """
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
        p.category
    ORDER BY
        total_revenue DESC;
    """

    run_query(
        conn,
        "Revenue by Product",
        revenue_by_product_query,
        ANALYTICS_OUTPUT_FILES["revenue_by_product"]
    )

    revenue_by_category_query = """
    SELECT
        p.category,
        SUM(f.total_amount) AS total_revenue
    FROM fact_sales f
    JOIN dim_products p
        ON f.product_id = p.product_id
    GROUP BY
        p.category
    ORDER BY
        total_revenue DESC;
    """

    run_query(
        conn,
        "Revenue by Category",
        revenue_by_category_query,
        ANALYTICS_OUTPUT_FILES["revenue_by_category"]
    )

    revenue_by_store_query = """
    SELECT
        s.store_name,
        s.city,
        SUM(f.total_amount) AS total_revenue
    FROM fact_sales f
    JOIN dim_stores s
        ON f.store_id = s.store_id
    GROUP BY
        s.store_name,
        s.city
    ORDER BY
        total_revenue DESC;
    """

    run_query(
        conn,
        "Revenue by Store",
        revenue_by_store_query,
        ANALYTICS_OUTPUT_FILES["revenue_by_store"]
    )

    top_customers_query = """
    SELECT
        c.customer_name,
        c.city,
        SUM(f.total_amount) AS total_spent
    FROM fact_sales f
    JOIN dim_customers c
        ON f.customer_id = c.customer_id
    GROUP BY
        c.customer_name,
        c.city
    ORDER BY
        total_spent DESC;
    """

    run_query(
        conn,
        "Top Customers by Spending",
        top_customers_query,
        ANALYTICS_OUTPUT_FILES["top_customers"]
    )

    monthly_revenue_query = """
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
        d.month_name
    ORDER BY
        d.year,
        d.month;
    """

    run_query(
        conn,
        "Monthly Revenue",
        monthly_revenue_query,
        ANALYTICS_OUTPUT_FILES["monthly_revenue"]
    )

    payment_method_query = """
    SELECT
        payment_method,
        COUNT(DISTINCT order_id) AS total_orders,
        SUM(total_amount) AS total_revenue
    FROM fact_sales
    GROUP BY
        payment_method
    ORDER BY
        total_revenue DESC;
    """

    run_query(
        conn,
        "Revenue by Payment Method",
        payment_method_query,
        ANALYTICS_OUTPUT_FILES["revenue_by_payment_method"]
    )

    average_order_value_query = """
    SELECT
        ROUND(
            SUM(total_amount) / COUNT(DISTINCT order_id),
            2
        ) AS average_order_value
    FROM fact_sales;
    """

    run_query(
        conn,
        "Average Order Value",
        average_order_value_query,
        ANALYTICS_OUTPUT_FILES["average_order_value"]
    )

    logging.info("Analytics layer completed successfully.")