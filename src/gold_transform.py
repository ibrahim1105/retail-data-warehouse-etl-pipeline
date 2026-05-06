import logging
import pandas as pd
from sqlalchemy import text

from config import BRONZE_SCHEMA, SILVER_SCHEMA, GOLD_SCHEMA
from database import create_postgres_engine


def setup_logging():
    """
    Configure basic logging for standalone Gold transformation runs.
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


def create_dim_customers(customers_df):
    """
    Create the Gold customer dimension table.
    """

    logging.info("Creating gold.dim_customers.")

    dim_customers = customers_df.copy()

    dim_customers["customer_id"] = dim_customers["customer_id"].astype(str).str.strip()

    dim_customers["customer_name"] = (
        dim_customers["customer_name"]
        .astype(str)
        .str.strip()
        .str.title()
    )

    dim_customers["email"] = (
        dim_customers["email"]
        .astype(str)
        .str.strip()
        .str.lower()
    )

    dim_customers["city"] = (
        dim_customers["city"]
        .astype(str)
        .str.strip()
        .str.title()
    )

    dim_customers["country"] = (
        dim_customers["country"]
        .astype(str)
        .str.strip()
        .str.upper()
    )

    dim_customers["signup_date"] = pd.to_datetime(
        dim_customers["signup_date"],
        errors="coerce"
    ).dt.date

    # Keep one customer record per customer_id for the Gold dimension
    dim_customers = dim_customers.drop_duplicates(
        subset=["customer_id"],
        keep="first"
    )

    dim_customers = dim_customers[
        [
            "customer_id",
            "customer_name",
            "email",
            "city",
            "country",
            "signup_date",
        ]
    ]

    return dim_customers


def create_dim_products(products_df):
    """
    Create the Gold product dimension table.
    """

    logging.info("Creating gold.dim_products.")

    dim_products = products_df.copy()

    dim_products["product_id"] = dim_products["product_id"].astype(str).str.strip()

    dim_products["product_name"] = (
        dim_products["product_name"]
        .astype(str)
        .str.strip()
        .str.title()
    )

    dim_products["category"] = (
        dim_products["category"]
        .astype(str)
        .str.strip()
        .str.title()
    )

    dim_products["unit_price"] = pd.to_numeric(
        dim_products["unit_price"],
        errors="coerce"
    )

    # Keep one product record per product_id
    dim_products = dim_products.drop_duplicates(
        subset=["product_id"],
        keep="first"
    )

    dim_products = dim_products[
        [
            "product_id",
            "product_name",
            "category",
            "unit_price",
        ]
    ]

    return dim_products


def create_dim_stores(stores_df):
    """
    Create the Gold store dimension table.
    """

    logging.info("Creating gold.dim_stores.")

    dim_stores = stores_df.copy()

    dim_stores["store_id"] = dim_stores["store_id"].astype(str).str.strip()

    dim_stores["store_name"] = (
        dim_stores["store_name"]
        .astype(str)
        .str.strip()
        .str.title()
    )

    dim_stores["city"] = (
        dim_stores["city"]
        .astype(str)
        .str.strip()
        .str.title()
    )

    dim_stores["country"] = (
        dim_stores["country"]
        .astype(str)
        .str.strip()
        .str.upper()
    )

    # Keep one store record per store_id
    dim_stores = dim_stores.drop_duplicates(
        subset=["store_id"],
        keep="first"
    )

    dim_stores = dim_stores[
        [
            "store_id",
            "store_name",
            "city",
            "country",
        ]
    ]

    return dim_stores


def create_fact_sales(valid_orders_df, valid_order_items_df, dim_products):
    """
    Create the Gold sales fact table by joining Silver valid orders,
    Silver valid order items, and Gold product pricing.
    """

    logging.info("Creating gold.fact_sales.")

    orders = valid_orders_df.copy()
    order_items = valid_order_items_df.copy()
    products = dim_products.copy()

    orders["order_id"] = orders["order_id"].astype(str).str.strip()
    order_items["order_id"] = order_items["order_id"].astype(str).str.strip()
    order_items["order_item_id"] = order_items["order_item_id"].astype(str).str.strip()
    order_items["product_id"] = order_items["product_id"].astype(str).str.strip()
    products["product_id"] = products["product_id"].astype(str).str.strip()

    # Join valid order items to valid orders
    fact_sales = order_items.merge(
        orders,
        on="order_id",
        how="inner"
    )

    # Join product price into fact table
    fact_sales = fact_sales.merge(
        products[["product_id", "unit_price"]],
        on="product_id",
        how="inner"
    )

    fact_sales["quantity"] = pd.to_numeric(
        fact_sales["quantity"],
        errors="coerce"
    )

    fact_sales["unit_price"] = pd.to_numeric(
        fact_sales["unit_price"],
        errors="coerce"
    )

    fact_sales["order_date"] = pd.to_datetime(
        fact_sales["order_date"],
        errors="coerce"
    ).dt.date

    fact_sales["total_amount"] = fact_sales["quantity"] * fact_sales["unit_price"]

    fact_sales = fact_sales[
        [
            "order_id",
            "order_item_id",
            "customer_id",
            "product_id",
            "store_id",
            "order_date",
            "payment_method",
            "quantity",
            "unit_price",
            "total_amount",
        ]
    ]

    return fact_sales


def create_dim_dates(fact_sales):
    """
    Create the Gold date dimension table from order dates in fact_sales.
    """

    logging.info("Creating gold.dim_dates.")

    dim_dates = pd.DataFrame()

    order_dates = pd.to_datetime(
        fact_sales["order_date"],
        errors="coerce"
    ).dropna().drop_duplicates()

    dim_dates["order_date"] = order_dates

    dim_dates["year"] = dim_dates["order_date"].dt.year
    dim_dates["month"] = dim_dates["order_date"].dt.month
    dim_dates["month_name"] = dim_dates["order_date"].dt.month_name()
    dim_dates["quarter"] = dim_dates["order_date"].dt.quarter
    dim_dates["day"] = dim_dates["order_date"].dt.day
    dim_dates["day_name"] = dim_dates["order_date"].dt.day_name()

    dim_dates["order_date"] = dim_dates["order_date"].dt.date

    dim_dates = dim_dates.sort_values("order_date").reset_index(drop=True)

    return dim_dates


def run_gold_transformations():
    """
    Run the Gold transformation process in PostgreSQL.

    Reads Bronze master tables and Silver valid transaction tables.
    Writes Gold dimension and fact tables.
    """

    setup_logging()

    logging.info("Starting PostgreSQL Gold transformation layer.")

    engine = create_postgres_engine()

    ensure_schema_exists(engine, GOLD_SCHEMA)

    # Read Bronze master/reference tables
    customers_df = read_table(engine, BRONZE_SCHEMA, "stg_customers")
    products_df = read_table(engine, BRONZE_SCHEMA, "stg_products")
    stores_df = read_table(engine, BRONZE_SCHEMA, "stg_stores")

    # Read Silver validated transaction tables
    valid_orders_df = read_table(engine, SILVER_SCHEMA, "valid_orders")
    valid_order_items_df = read_table(engine, SILVER_SCHEMA, "valid_order_items")

    logging.info("Source tables loaded for Gold transformation.")

    # Create dimensions
    dim_customers = create_dim_customers(customers_df)
    dim_products = create_dim_products(products_df)
    dim_stores = create_dim_stores(stores_df)

    logging.info("Gold dimension tables created.")

    # Create fact table
    fact_sales = create_fact_sales(
        valid_orders_df=valid_orders_df,
        valid_order_items_df=valid_order_items_df,
        dim_products=dim_products
    )

    logging.info("Gold fact table created.")

    # Create date dimension
    dim_dates = create_dim_dates(fact_sales)

    logging.info("Gold date dimension created.")

    # Write Gold tables
    write_table(dim_customers, engine, GOLD_SCHEMA, "dim_customers")
    write_table(dim_products, engine, GOLD_SCHEMA, "dim_products")
    write_table(dim_stores, engine, GOLD_SCHEMA, "dim_stores")
    write_table(dim_dates, engine, GOLD_SCHEMA, "dim_dates")
    write_table(fact_sales, engine, GOLD_SCHEMA, "fact_sales")

    logging.info("Gold Transformation Summary:")
    logging.info(f"gold.dim_customers rows: {len(dim_customers):,}")
    logging.info(f"gold.dim_products rows: {len(dim_products):,}")
    logging.info(f"gold.dim_stores rows: {len(dim_stores):,}")
    logging.info(f"gold.dim_dates rows: {len(dim_dates):,}")
    logging.info(f"gold.fact_sales rows: {len(fact_sales):,}")

    logging.info("PostgreSQL Gold transformation layer completed successfully.")


if __name__ == "__main__":
    run_gold_transformations()