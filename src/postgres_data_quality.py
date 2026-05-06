import logging
import pandas as pd
from sqlalchemy import text

from config import (
    BRONZE_SCHEMA,
    SILVER_SCHEMA,
    GOLD_SCHEMA,
    DQ_SCHEMA,
    PROCESSED_DATA_DIR,
)
from database import create_postgres_engine


def setup_logging():
    """
    Configure basic logging for standalone PostgreSQL data quality checks.
    """

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s"
    )


def ensure_schema_exists(engine, schema_name):
    """
    Create a PostgreSQL schema if it does not already exist.
    """

    with engine.begin() as connection:
        connection.execute(
            text(f"CREATE SCHEMA IF NOT EXISTS {schema_name};")
        )


def run_scalar_query(engine, query):
    """
    Run a SQL query that returns a single value.
    """

    with engine.connect() as connection:
        result = connection.execute(text(query))
        return result.scalar()


def add_quality_check(results, layer, table_name, check_name, status, actual_value, expected_value, details):
    """
    Add one data quality check result.
    """

    results.append(
        {
            "layer": layer,
            "table_name": table_name,
            "check_name": check_name,
            "status": status,
            "actual_value": actual_value,
            "expected_value": expected_value,
            "details": details,
        }
    )


def run_postgres_data_quality_checks():
    """
    Run PostgreSQL data quality checks across Bronze, Silver, and Gold layers.

    Writes:
        dq.data_quality_summary
        data/processed/data_quality_summary.csv
    """

    setup_logging()

    logging.info("Starting PostgreSQL data quality checks.")

    engine = create_postgres_engine()

    ensure_schema_exists(engine, DQ_SCHEMA)

    results = []

    # ---------------------------------------------------------
    # 1. Completeness checks
    # ---------------------------------------------------------

    missing_order_dates = run_scalar_query(
        engine,
        f"""
        SELECT COUNT(*)
        FROM {BRONZE_SCHEMA}.stg_orders
        WHERE order_date IS NULL
           OR TRIM(CAST(order_date AS TEXT)) = ''
           OR LOWER(TRIM(CAST(order_date AS TEXT))) IN ('none', 'nan', 'nat');
        """
    )

    add_quality_check(
        results,
        "Bronze",
        "stg_orders",
        "Completeness - order_date should not be missing",
        "PASS" if missing_order_dates == 0 else "FAIL",
        missing_order_dates,
        0,
        "Checks whether order_date is missing in Bronze orders data.",
    )

    missing_customer_ids = run_scalar_query(
        engine,
        f"""
        SELECT COUNT(*)
        FROM {BRONZE_SCHEMA}.stg_orders
        WHERE customer_id IS NULL
           OR TRIM(CAST(customer_id AS TEXT)) = '';
        """
    )

    add_quality_check(
        results,
        "Bronze",
        "stg_orders",
        "Completeness - customer_id should not be missing",
        "PASS" if missing_customer_ids == 0 else "FAIL",
        missing_customer_ids,
        0,
        "Checks whether customer_id is missing in Bronze orders data.",
    )

    missing_product_ids = run_scalar_query(
        engine,
        f"""
        SELECT COUNT(*)
        FROM {BRONZE_SCHEMA}.stg_order_items
        WHERE product_id IS NULL
           OR TRIM(CAST(product_id AS TEXT)) = '';
        """
    )

    add_quality_check(
        results,
        "Bronze",
        "stg_order_items",
        "Completeness - product_id should not be missing",
        "PASS" if missing_product_ids == 0 else "FAIL",
        missing_product_ids,
        0,
        "Checks whether product_id is missing in Bronze order items data.",
    )

    # ---------------------------------------------------------
    # 2. Validity checks
    # ---------------------------------------------------------

    invalid_customer_count = run_scalar_query(
        engine,
        f"""
        SELECT COUNT(*)
        FROM {BRONZE_SCHEMA}.stg_orders o
        LEFT JOIN {BRONZE_SCHEMA}.stg_customers c
            ON CAST(o.customer_id AS TEXT) = CAST(c.customer_id AS TEXT)
        WHERE c.customer_id IS NULL;
        """
    )

    add_quality_check(
        results,
        "Bronze",
        "stg_orders",
        "Validity - customer_id should exist in customer master",
        "PASS" if invalid_customer_count == 0 else "FAIL",
        invalid_customer_count,
        0,
        "Checks whether each Bronze order has a valid customer_id.",
    )

    invalid_store_count = run_scalar_query(
        engine,
        f"""
        SELECT COUNT(*)
        FROM {BRONZE_SCHEMA}.stg_orders o
        LEFT JOIN {BRONZE_SCHEMA}.stg_stores s
            ON CAST(o.store_id AS TEXT) = CAST(s.store_id AS TEXT)
        WHERE s.store_id IS NULL;
        """
    )

    add_quality_check(
        results,
        "Bronze",
        "stg_orders",
        "Validity - store_id should exist in store master",
        "PASS" if invalid_store_count == 0 else "FAIL",
        invalid_store_count,
        0,
        "Checks whether each Bronze order has a valid store_id.",
    )

    invalid_product_count = run_scalar_query(
        engine,
        f"""
        SELECT COUNT(*)
        FROM {BRONZE_SCHEMA}.stg_order_items oi
        LEFT JOIN {BRONZE_SCHEMA}.stg_products p
            ON CAST(oi.product_id AS TEXT) = CAST(p.product_id AS TEXT)
        WHERE p.product_id IS NULL;
        """
    )

    add_quality_check(
        results,
        "Bronze",
        "stg_order_items",
        "Validity - product_id should exist in product master",
        "PASS" if invalid_product_count == 0 else "FAIL",
        invalid_product_count,
        0,
        "Checks whether each Bronze order item has a valid product_id.",
    )

    # ---------------------------------------------------------
    # 3. Uniqueness checks
    # ---------------------------------------------------------

    duplicate_order_ids = run_scalar_query(
        engine,
        f"""
        SELECT COUNT(*)
        FROM (
            SELECT order_id
            FROM {BRONZE_SCHEMA}.stg_orders
            GROUP BY order_id
            HAVING COUNT(*) > 1
        ) duplicated_orders;
        """
    )

    add_quality_check(
        results,
        "Bronze",
        "stg_orders",
        "Uniqueness - order_id should be unique",
        "PASS" if duplicate_order_ids == 0 else "FAIL",
        duplicate_order_ids,
        0,
        "Counts duplicated order_id values in Bronze orders data.",
    )

    duplicate_order_item_ids = run_scalar_query(
        engine,
        f"""
        SELECT COUNT(*)
        FROM (
            SELECT order_item_id
            FROM {BRONZE_SCHEMA}.stg_order_items
            GROUP BY order_item_id
            HAVING COUNT(*) > 1
        ) duplicated_order_items;
        """
    )

    add_quality_check(
        results,
        "Bronze",
        "stg_order_items",
        "Uniqueness - order_item_id should be unique",
        "PASS" if duplicate_order_item_ids == 0 else "FAIL",
        duplicate_order_item_ids,
        0,
        "Counts duplicated order_item_id values in Bronze order items data.",
    )

    duplicate_customer_ids = run_scalar_query(
        engine,
        f"""
        SELECT COUNT(*)
        FROM (
            SELECT customer_id
            FROM {BRONZE_SCHEMA}.stg_customers
            GROUP BY customer_id
            HAVING COUNT(*) > 1
        ) duplicated_customers;
        """
    )

    add_quality_check(
        results,
        "Bronze",
        "stg_customers",
        "Uniqueness - customer_id should be unique",
        "PASS" if duplicate_customer_ids == 0 else "FAIL",
        duplicate_customer_ids,
        0,
        "Counts duplicated customer_id values in Bronze customer data.",
    )

    # ---------------------------------------------------------
    # 4. Consistency checks
    # ---------------------------------------------------------

    invalid_email_count = run_scalar_query(
        engine,
        f"""
        SELECT COUNT(*)
        FROM {GOLD_SCHEMA}.dim_customers
        WHERE email IS NULL
           OR email NOT LIKE '%@%';
        """
    )

    add_quality_check(
        results,
        "Gold",
        "dim_customers",
        "Consistency - email should contain @",
        "PASS" if invalid_email_count == 0 else "FAIL",
        invalid_email_count,
        0,
        "Checks whether customer email addresses follow a basic valid pattern.",
    )

    blank_country_count = run_scalar_query(
        engine,
        f"""
        SELECT COUNT(*)
        FROM {GOLD_SCHEMA}.dim_customers
        WHERE country IS NULL
           OR TRIM(country) = '';
        """
    )

    add_quality_check(
        results,
        "Gold",
        "dim_customers",
        "Consistency - country should not be blank",
        "PASS" if blank_country_count == 0 else "FAIL",
        blank_country_count,
        0,
        "Checks whether country values are populated in the customer dimension.",
    )

    # ---------------------------------------------------------
    # 5. Accuracy checks
    # ---------------------------------------------------------

    inaccurate_total_amount = run_scalar_query(
        engine,
        f"""
        SELECT COUNT(*)
        FROM {GOLD_SCHEMA}.fact_sales
        WHERE ROUND(total_amount::numeric, 2)
              <>
              ROUND((quantity * unit_price)::numeric, 2);
        """
    )

    add_quality_check(
        results,
        "Gold",
        "fact_sales",
        "Accuracy - total_amount should equal quantity multiplied by unit_price",
        "PASS" if inaccurate_total_amount == 0 else "FAIL",
        inaccurate_total_amount,
        0,
        "Checks whether total_amount calculation is accurate.",
    )

    negative_revenue_count = run_scalar_query(
        engine,
        f"""
        SELECT COUNT(*)
        FROM {GOLD_SCHEMA}.fact_sales
        WHERE total_amount < 0;
        """
    )

    add_quality_check(
        results,
        "Gold",
        "fact_sales",
        "Accuracy - total_amount should not be negative",
        "PASS" if negative_revenue_count == 0 else "FAIL",
        negative_revenue_count,
        0,
        "Checks whether revenue values are negative.",
    )

    # ---------------------------------------------------------
    # 6. Timeliness checks
    # ---------------------------------------------------------

    future_order_count = run_scalar_query(
        engine,
        f"""
        SELECT COUNT(*)
        FROM {GOLD_SCHEMA}.fact_sales
        WHERE order_date > CURRENT_DATE;
        """
    )

    add_quality_check(
        results,
        "Gold",
        "fact_sales",
        "Timeliness - order_date should not be in the future",
        "PASS" if future_order_count == 0 else "FAIL",
        future_order_count,
        0,
        "Checks whether any order date is greater than today's date.",
    )

    # ---------------------------------------------------------
    # 7. Reconciliation checks
    # ---------------------------------------------------------

    order_reconciliation_failures = run_scalar_query(
        engine,
        f"""
        SELECT COUNT(*)
        FROM analytics.vw_reconciliation_summary
        WHERE entity_name = 'orders'
          AND reconciliation_status <> 'PASS';
        """
    )

    add_quality_check(
        results,
        "Silver",
        "valid_orders + rejected_orders",
        "Reconciliation - Bronze orders should equal Silver valid plus rejected orders",
        "PASS" if order_reconciliation_failures == 0 else "FAIL",
        order_reconciliation_failures,
        0,
        "Checks whether all Bronze orders are accounted for in Silver valid/rejected tables.",
    )

    order_item_reconciliation_failures = run_scalar_query(
        engine,
        f"""
        SELECT COUNT(*)
        FROM analytics.vw_reconciliation_summary
        WHERE entity_name = 'order_items'
          AND reconciliation_status <> 'PASS';
        """
    )

    add_quality_check(
        results,
        "Silver",
        "valid_order_items + rejected_order_items",
        "Reconciliation - Bronze order items should equal Silver valid plus rejected order items",
        "PASS" if order_item_reconciliation_failures == 0 else "FAIL",
        order_item_reconciliation_failures,
        0,
        "Checks whether all Bronze order items are accounted for in Silver valid/rejected tables.",
    )

    silver_to_gold_failures = run_scalar_query(
        engine,
        f"""
        SELECT COUNT(*)
        FROM analytics.vw_reconciliation_summary
        WHERE entity_name = 'silver_to_gold_sales'
          AND reconciliation_status <> 'PASS';
        """
    )

    add_quality_check(
        results,
        "Gold",
        "fact_sales",
        "Reconciliation - Silver valid order items should equal Gold fact_sales rows",
        "PASS" if silver_to_gold_failures == 0 else "FAIL",
        silver_to_gold_failures,
        0,
        "Checks whether every valid order item is represented in Gold fact_sales.",
    )

    # ---------------------------------------------------------
    # Write output
    # ---------------------------------------------------------

    data_quality_df = pd.DataFrame(results)

    data_quality_df.to_sql(
        "data_quality_summary",
        engine,
        schema=DQ_SCHEMA,
        if_exists="replace",
        index=False
    )

    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)

    output_path = PROCESSED_DATA_DIR / "data_quality_summary.csv"

    data_quality_df.to_csv(output_path, index=False)

    passed_checks = len(data_quality_df[data_quality_df["status"] == "PASS"])
    failed_checks = len(data_quality_df[data_quality_df["status"] == "FAIL"])

    logging.info("PostgreSQL Data Quality Summary:")
    logging.info(f"Total checks: {len(data_quality_df)}")
    logging.info(f"Passed checks: {passed_checks}")
    logging.info(f"Failed checks: {failed_checks}")

    if failed_checks > 0:
        logging.warning("Some data quality checks failed. Review dq.data_quality_summary and data_quality_summary.csv.")

    logging.info(f"Data quality summary table written to {DQ_SCHEMA}.data_quality_summary")
    logging.info(f"Data quality summary CSV written to {output_path}")
    logging.info("PostgreSQL data quality checks completed successfully.")


if __name__ == "__main__":
    run_postgres_data_quality_checks()