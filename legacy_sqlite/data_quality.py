import logging
import pandas as pd

from config import PROCESSED_DATA_DIR


def add_quality_check(results, layer, table_name, check_name, status, actual_value, expected_value, details):
    """
    Add one data quality check result to the results list.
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


def run_data_quality_checks(conn):
    """
    Run data quality and reconciliation checks across Bronze, Silver, and Gold layers.
    Save the results as a CSV file in data/processed/.
    """

    logging.info("Starting data quality checks.")

    results = []

    # Read required tables
    stg_orders = pd.read_sql_query("SELECT * FROM stg_orders", conn)
    stg_order_items = pd.read_sql_query("SELECT * FROM stg_order_items", conn)
    stg_customers = pd.read_sql_query("SELECT * FROM stg_customers", conn)
    stg_products = pd.read_sql_query("SELECT * FROM stg_products", conn)
    stg_stores = pd.read_sql_query("SELECT * FROM stg_stores", conn)

    valid_orders = pd.read_sql_query("SELECT * FROM valid_orders", conn)
    valid_order_items = pd.read_sql_query("SELECT * FROM valid_order_items", conn)
    rejected_orders = pd.read_sql_query("SELECT * FROM rejected_orders", conn)
    rejected_order_items = pd.read_sql_query("SELECT * FROM rejected_order_items", conn)

    fact_sales = pd.read_sql_query("SELECT * FROM fact_sales", conn)
    dim_customers = pd.read_sql_query("SELECT * FROM dim_customers", conn)
    dim_products = pd.read_sql_query("SELECT * FROM dim_products", conn)
    dim_stores = pd.read_sql_query("SELECT * FROM dim_stores", conn)

    # ---------------------------------------------------------
    # 1. Completeness Checks
    # ---------------------------------------------------------

    missing_order_dates = stg_orders["order_date"].isna().sum()

    add_quality_check(
        results,
        "Bronze",
        "stg_orders",
        "Completeness - order_date should not be missing",
        "PASS" if missing_order_dates == 0 else "FAIL",
        missing_order_dates,
        0,
        "Checks whether order_date is missing in raw orders data.",
    )

    missing_customer_ids = stg_orders["customer_id"].isna().sum()

    add_quality_check(
        results,
        "Bronze",
        "stg_orders",
        "Completeness - customer_id should not be missing",
        "PASS" if missing_customer_ids == 0 else "FAIL",
        missing_customer_ids,
        0,
        "Checks whether customer_id is missing in raw orders data.",
    )

    missing_product_ids = stg_order_items["product_id"].isna().sum()

    add_quality_check(
        results,
        "Bronze",
        "stg_order_items",
        "Completeness - product_id should not be missing",
        "PASS" if missing_product_ids == 0 else "FAIL",
        missing_product_ids,
        0,
        "Checks whether product_id is missing in raw order items data.",
    )

    # ---------------------------------------------------------
    # 2. Validity Checks
    # ---------------------------------------------------------

    invalid_customer_count = len(
        stg_orders[~stg_orders["customer_id"].isin(stg_customers["customer_id"])]
    )

    add_quality_check(
        results,
        "Bronze",
        "stg_orders",
        "Validity - customer_id should exist in customer master",
        "PASS" if invalid_customer_count == 0 else "FAIL",
        invalid_customer_count,
        0,
        "Checks whether each order has a valid customer_id.",
    )

    invalid_store_count = len(
        stg_orders[~stg_orders["store_id"].isin(stg_stores["store_id"])]
    )

    add_quality_check(
        results,
        "Bronze",
        "stg_orders",
        "Validity - store_id should exist in store master",
        "PASS" if invalid_store_count == 0 else "FAIL",
        invalid_store_count,
        0,
        "Checks whether each order has a valid store_id.",
    )

    invalid_product_count = len(
        stg_order_items[~stg_order_items["product_id"].isin(stg_products["product_id"])]
    )

    add_quality_check(
        results,
        "Bronze",
        "stg_order_items",
        "Validity - product_id should exist in product master",
        "PASS" if invalid_product_count == 0 else "FAIL",
        invalid_product_count,
        0,
        "Checks whether each order item has a valid product_id.",
    )

    # ---------------------------------------------------------
    # 3. Uniqueness Checks
    # ---------------------------------------------------------

    duplicate_order_ids = stg_orders["order_id"].duplicated().sum()

    add_quality_check(
        results,
        "Bronze",
        "stg_orders",
        "Uniqueness - order_id should be unique",
        "PASS" if duplicate_order_ids == 0 else "FAIL",
        duplicate_order_ids,
        0,
        "Checks whether order_id is duplicated in raw orders data.",
    )

    duplicate_order_item_ids = stg_order_items["order_item_id"].duplicated().sum()

    add_quality_check(
        results,
        "Bronze",
        "stg_order_items",
        "Uniqueness - order_item_id should be unique",
        "PASS" if duplicate_order_item_ids == 0 else "FAIL",
        duplicate_order_item_ids,
        0,
        "Checks whether order_item_id is duplicated in raw order items data.",
    )

    duplicate_customer_ids = stg_customers["customer_id"].duplicated().sum()

    add_quality_check(
        results,
        "Bronze",
        "stg_customers",
        "Uniqueness - customer_id should be unique",
        "PASS" if duplicate_customer_ids == 0 else "FAIL",
        duplicate_customer_ids,
        0,
        "Checks whether customer_id is duplicated in customer master data.",
    )

    # ---------------------------------------------------------
    # 4. Consistency Checks
    # ---------------------------------------------------------

    invalid_email_count = len(
        dim_customers[~dim_customers["email"].astype(str).str.contains("@", na=False)]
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

    invalid_country_count = len(
        dim_customers[dim_customers["country"].astype(str).str.len() == 0]
    )

    add_quality_check(
        results,
        "Gold",
        "dim_customers",
        "Consistency - country should not be blank",
        "PASS" if invalid_country_count == 0 else "FAIL",
        invalid_country_count,
        0,
        "Checks whether country values are populated in the customer dimension.",
    )

    # ---------------------------------------------------------
    # 5. Accuracy Checks
    # ---------------------------------------------------------

    fact_sales["calculated_total_amount"] = fact_sales["quantity"] * fact_sales["unit_price"]

    inaccurate_total_amount = len(
        fact_sales[fact_sales["total_amount"] != fact_sales["calculated_total_amount"]]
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

    negative_revenue_count = len(fact_sales[fact_sales["total_amount"] < 0])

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
    # 6. Timeliness Checks
    # ---------------------------------------------------------

    order_dates = pd.to_datetime(fact_sales["order_date"], errors="coerce")
    future_order_count = len(fact_sales[order_dates > pd.Timestamp.today()])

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
    # 7. Reconciliation Checks
    # ---------------------------------------------------------

    bronze_orders_count = len(stg_orders)
    silver_orders_count = len(valid_orders) + len(rejected_orders)

    add_quality_check(
        results,
        "Silver",
        "valid_orders + rejected_orders",
        "Reconciliation - Bronze orders should equal Silver valid plus rejected orders",
        "PASS" if bronze_orders_count == silver_orders_count else "FAIL",
        silver_orders_count,
        bronze_orders_count,
        "Checks whether all Bronze orders are accounted for in Silver valid/rejected tables.",
    )

    bronze_order_items_count = len(stg_order_items)
    silver_order_items_count = len(valid_order_items) + len(rejected_order_items)

    add_quality_check(
        results,
        "Silver",
        "valid_order_items + rejected_order_items",
        "Reconciliation - Bronze order items should equal Silver valid plus rejected order items",
        "PASS" if bronze_order_items_count == silver_order_items_count else "FAIL",
        silver_order_items_count,
        bronze_order_items_count,
        "Checks whether all Bronze order items are accounted for in Silver valid/rejected tables.",
    )

    silver_valid_items_count = len(valid_order_items)
    gold_fact_sales_count = len(fact_sales)

    add_quality_check(
        results,
        "Gold",
        "fact_sales",
        "Reconciliation - Silver valid order items should equal Gold fact_sales rows",
        "PASS" if silver_valid_items_count == gold_fact_sales_count else "FAIL",
        gold_fact_sales_count,
        silver_valid_items_count,
        "Checks whether every valid order item is represented in the Gold fact_sales table.",
    )

    # ---------------------------------------------------------
    # Save data quality report
    # ---------------------------------------------------------

    data_quality_df = pd.DataFrame(results)

    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)

    output_path = PROCESSED_DATA_DIR / "data_quality_summary.csv"

    data_quality_df.to_csv(output_path, index=False)

    logging.info(f"Data quality summary saved to: {output_path}")

    passed_checks = len(data_quality_df[data_quality_df["status"] == "PASS"])
    failed_checks = len(data_quality_df[data_quality_df["status"] == "FAIL"])

    logging.info("Data Quality Summary:")
    logging.info(f"Total checks: {len(data_quality_df)}")
    logging.info(f"Passed checks: {passed_checks}")
    logging.info(f"Failed checks: {failed_checks}")

    if failed_checks > 0:
        logging.warning("Some data quality checks failed. Review data_quality_summary.csv.")

    logging.info("Data quality checks completed.")

    return data_quality_df