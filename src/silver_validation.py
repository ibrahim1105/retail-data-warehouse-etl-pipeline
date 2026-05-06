import logging
import pandas as pd
from sqlalchemy import text

from config import BRONZE_SCHEMA, SILVER_SCHEMA, ANALYTICS_SCHEMA
from database import create_postgres_engine


def setup_logging():
    """
    Configure basic logging for standalone Silver validation runs.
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


def read_table(engine, schema_name, table_name):
    """
    Read a PostgreSQL table into a pandas DataFrame.
    """

    query = f"SELECT * FROM {schema_name}.{table_name};"

    df = pd.read_sql_query(query, engine)

    return df


def append_rejection_reason(existing_reason, new_reason):
    """
    Append a rejection reason to an existing reason string.

    If the row already has a reason, append the new reason using '; '.
    """

    if existing_reason == "":
        return new_reason

    return f"{existing_reason}; {new_reason}"


def add_reason_to_mask(reason_series, mask, reason_text):
    """
    Add a rejection reason to rows where mask is True.
    """

    reason_series.loc[mask] = reason_series.loc[mask].apply(
        lambda existing_reason: append_rejection_reason(existing_reason, reason_text)
    )

    return reason_series


def validate_orders(orders_df, customers_df, stores_df):
    """
    Validate Bronze orders and split them into valid and rejected orders.
    """

    logging.info("Validating orders data.")

    orders = orders_df.copy()

    rejection_reason = pd.Series("", index=orders.index, dtype="object")

    # Rule 1: order_date must not be missing
    missing_order_date_mask = (
        orders["order_date"].isna()
        | (orders["order_date"].astype(str).str.strip() == "")
        | (orders["order_date"].astype(str).str.lower().isin(["none", "nan", "nat"]))
    )

    rejection_reason = add_reason_to_mask(
        rejection_reason,
        missing_order_date_mask,
        "Missing order_date"
    )

    # Rule 2: customer_id must exist in customer master
    valid_customer_ids = set(customers_df["customer_id"].astype(str))

    invalid_customer_mask = ~orders["customer_id"].astype(str).isin(valid_customer_ids)

    rejection_reason = add_reason_to_mask(
        rejection_reason,
        invalid_customer_mask,
        "Invalid customer_id"
    )

    # Rule 3: store_id must exist in store master
    valid_store_ids = set(stores_df["store_id"].astype(str))

    invalid_store_mask = ~orders["store_id"].astype(str).isin(valid_store_ids)

    rejection_reason = add_reason_to_mask(
        rejection_reason,
        invalid_store_mask,
        "Invalid store_id"
    )

    # Rule 4: duplicate order_id should be rejected except first occurrence
    duplicate_order_mask = orders["order_id"].astype(str).duplicated(keep="first")

    rejection_reason = add_reason_to_mask(
        rejection_reason,
        duplicate_order_mask,
        "Duplicate order_id"
    )

    orders["rejection_reason"] = rejection_reason

    rejected_orders_df = orders[orders["rejection_reason"] != ""].copy()
    valid_orders_df = orders[orders["rejection_reason"] == ""].copy()

    valid_orders_df = valid_orders_df.drop(columns=["rejection_reason"])

    logging.info(f"Total Bronze orders: {len(orders_df):,}")
    logging.info(f"Valid Silver orders: {len(valid_orders_df):,}")
    logging.info(f"Rejected Silver orders: {len(rejected_orders_df):,}")

    return valid_orders_df, rejected_orders_df


def validate_order_items(order_items_df, valid_orders_df, products_df):
    """
    Validate Bronze order items and split them into valid and rejected order items.
    """

    logging.info("Validating order items data.")

    order_items = order_items_df.copy()

    rejection_reason = pd.Series("", index=order_items.index, dtype="object")

    # Rule 1: order_id must exist in valid Silver orders
    valid_order_ids = set(valid_orders_df["order_id"].astype(str))

    invalid_order_mask = ~order_items["order_id"].astype(str).isin(valid_order_ids)

    rejection_reason = add_reason_to_mask(
        rejection_reason,
        invalid_order_mask,
        "Invalid order_id"
    )

    # Rule 2: product_id must exist in product master
    valid_product_ids = set(products_df["product_id"].astype(str))

    invalid_product_mask = ~order_items["product_id"].astype(str).isin(valid_product_ids)

    rejection_reason = add_reason_to_mask(
        rejection_reason,
        invalid_product_mask,
        "Invalid product_id"
    )

    # Rule 3: quantity must be numeric and greater than zero
    quantity_numeric = pd.to_numeric(order_items["quantity"], errors="coerce")

    non_numeric_quantity_mask = quantity_numeric.isna()

    rejection_reason = add_reason_to_mask(
        rejection_reason,
        non_numeric_quantity_mask,
        "Non-numeric quantity"
    )

    invalid_quantity_mask = quantity_numeric.notna() & (quantity_numeric <= 0)

    rejection_reason = add_reason_to_mask(
        rejection_reason,
        invalid_quantity_mask,
        "Invalid quantity"
    )

    # Rule 4: duplicate order_item_id should be rejected except first occurrence
    duplicate_order_item_mask = order_items["order_item_id"].astype(str).duplicated(keep="first")

    rejection_reason = add_reason_to_mask(
        rejection_reason,
        duplicate_order_item_mask,
        "Duplicate order_item_id"
    )

    order_items["rejection_reason"] = rejection_reason

    rejected_order_items_df = order_items[order_items["rejection_reason"] != ""].copy()
    valid_order_items_df = order_items[order_items["rejection_reason"] == ""].copy()

    valid_order_items_df = valid_order_items_df.drop(columns=["rejection_reason"])

    # Convert quantity in valid table to numeric for downstream processing
    valid_order_items_df["quantity"] = pd.to_numeric(
        valid_order_items_df["quantity"],
        errors="coerce"
    )

    logging.info(f"Total Bronze order items: {len(order_items_df):,}")
    logging.info(f"Valid Silver order items: {len(valid_order_items_df):,}")
    logging.info(f"Rejected Silver order items: {len(rejected_order_items_df):,}")

    return valid_order_items_df, rejected_order_items_df

def drop_dependent_analytics_views(engine):
    """
    Drop analytics views before rebuilding Silver tables.

    PostgreSQL does not allow dropping/replacing a table if a view depends on it.
    Since analytics views are recreated later in the pipeline, it is safe to drop them here.
    """

    logging.info("Dropping dependent analytics views before rebuilding Silver tables.")

    views_to_drop = [
        "vw_revenue_by_product",
        "vw_revenue_by_category",
        "vw_revenue_by_store",
        "vw_top_customers",
        "vw_monthly_revenue",
        "vw_payment_method_revenue",
        "vw_total_revenue",
        "vw_average_order_value",
        "vw_gold_summary",
        "vw_reconciliation_summary",
    ]

    with engine.begin() as connection:
        for view_name in views_to_drop:
            connection.execute(
                text(f"DROP VIEW IF EXISTS {ANALYTICS_SCHEMA}.{view_name};")
            )

    logging.info("Dependent analytics views dropped successfully.")

def write_table(df, engine, schema_name, table_name):
    """
    Write a DataFrame to PostgreSQL.
    Existing table is replaced.
    """

    df.to_sql(
        table_name,
        engine,
        schema=schema_name,
        if_exists="replace",
        index=False
    )

    logging.info(f"Written table: {schema_name}.{table_name} with {len(df):,} rows")


def run_silver_validation():
    """
    Run the Silver validation process in PostgreSQL.

    Reads Bronze tables and writes Silver valid/rejected tables.
    """

    setup_logging()

    logging.info("Starting PostgreSQL Silver validation layer.")

    engine = create_postgres_engine()

    ensure_schema_exists(engine, SILVER_SCHEMA)

    # Read Bronze tables
    customers_df = read_table(engine, BRONZE_SCHEMA, "stg_customers")
    products_df = read_table(engine, BRONZE_SCHEMA, "stg_products")
    stores_df = read_table(engine, BRONZE_SCHEMA, "stg_stores")
    orders_df = read_table(engine, BRONZE_SCHEMA, "stg_orders")
    order_items_df = read_table(engine, BRONZE_SCHEMA, "stg_order_items")

    logging.info("Bronze tables loaded for Silver validation.")

    # Validate orders
    valid_orders_df, rejected_orders_df = validate_orders(
        orders_df=orders_df,
        customers_df=customers_df,
        stores_df=stores_df
    )

    # Validate order items
    valid_order_items_df, rejected_order_items_df = validate_order_items(
        order_items_df=order_items_df,
        valid_orders_df=valid_orders_df,
        products_df=products_df
    )

    # Drop dependent analytics views before replacing Silver tables
    drop_dependent_analytics_views(engine)

    # Write Silver tables
    write_table(valid_orders_df, engine, SILVER_SCHEMA, "valid_orders")
    write_table(valid_order_items_df, engine, SILVER_SCHEMA, "valid_order_items")
    write_table(rejected_orders_df, engine, SILVER_SCHEMA, "rejected_orders")
    write_table(rejected_order_items_df, engine, SILVER_SCHEMA, "rejected_order_items")

    logging.info("PostgreSQL Silver validation layer completed successfully.")


if __name__ == "__main__":
    run_silver_validation()