import logging
import pandas as pd


def create_dim_customers(customers_df):
    """
    Create the customer dimension table.
    """

    dim_customers = customers_df.copy()

    # Standardise customer name
    dim_customers["customer_name"] = (
        dim_customers["customer_name"]
        .astype(str)
        .str.strip()
        .str.title()
    )

    # Standardise email
    dim_customers["email"] = (
        dim_customers["email"]
        .astype(str)
        .str.strip()
        .str.lower()
    )

    # Standardise city and country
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

    # Convert signup_date to proper date
    dim_customers["signup_date"] = pd.to_datetime(
        dim_customers["signup_date"],
        errors="coerce"
    ).dt.date

    # Keep required columns only
    dim_customers = dim_customers[
        [
            "customer_id",
            "customer_name",
            "email",
            "city",
            "country",
            "signup_date"
        ]
    ]

    return dim_customers


def create_dim_products(products_df):
    """
    Create the product dimension table.
    """

    dim_products = products_df.copy()

    # Standardise product name and category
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

    # Convert unit_price to numeric
    dim_products["unit_price"] = pd.to_numeric(
        dim_products["unit_price"],
        errors="coerce"
    )

    # Keep required columns only
    dim_products = dim_products[
        [
            "product_id",
            "product_name",
            "category",
            "unit_price"
        ]
    ]

    return dim_products


def create_dim_stores(stores_df):
    """
    Create the store dimension table.
    """

    dim_stores = stores_df.copy()

    # Standardise store name, city, and country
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

    # Keep required columns only
    dim_stores = dim_stores[
        [
            "store_id",
            "store_name",
            "city",
            "country"
        ]
    ]

    return dim_stores


def create_fact_sales(valid_orders_df, valid_order_items_df, dim_products):
    """
    Create the sales fact table by joining valid orders,
    valid order items, and product price data.
    """

    # Join order items with orders
    fact_sales = valid_order_items_df.merge(
        valid_orders_df,
        on="order_id",
        how="inner"
    )

    # Join product price from dim_products
    fact_sales = fact_sales.merge(
        dim_products[["product_id", "unit_price"]],
        on="product_id",
        how="inner"
    )

    # Convert quantity and unit_price to numeric
    fact_sales["quantity"] = pd.to_numeric(
        fact_sales["quantity"],
        errors="coerce"
    )

    fact_sales["unit_price"] = pd.to_numeric(
        fact_sales["unit_price"],
        errors="coerce"
    )

    # Convert order_date
    fact_sales["order_date"] = pd.to_datetime(
        fact_sales["order_date"],
        errors="coerce"
    ).dt.date

    # Create total amount
    fact_sales["total_amount"] = fact_sales["quantity"] * fact_sales["unit_price"]

    # Keep required columns only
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
            "total_amount"
        ]
    ]

    return fact_sales


def create_dim_dates(fact_sales):
    """
    Create a date dimension table from order dates in fact_sales.
    """

    dim_dates = pd.DataFrame()
    dim_dates["order_date"] = pd.to_datetime(fact_sales["order_date"]).drop_duplicates()

    dim_dates["year"] = dim_dates["order_date"].dt.year
    dim_dates["month"] = dim_dates["order_date"].dt.month
    dim_dates["month_name"] = dim_dates["order_date"].dt.month_name()
    dim_dates["quarter"] = dim_dates["order_date"].dt.quarter
    dim_dates["day"] = dim_dates["order_date"].dt.day
    dim_dates["day_name"] = dim_dates["order_date"].dt.day_name()

    dim_dates["order_date"] = dim_dates["order_date"].dt.date

    dim_dates = dim_dates.sort_values("order_date").reset_index(drop=True)

    return dim_dates


def run_transformations(conn):
    """
    Read staging and valid tables, create dimension and fact tables,
    and save them into the SQLite database.
    """

    logging.info("Starting transformation layer.")

    # Read required tables from SQLite
    customers_df = pd.read_sql_query("SELECT * FROM stg_customers", conn)
    products_df = pd.read_sql_query("SELECT * FROM stg_products", conn)
    stores_df = pd.read_sql_query("SELECT * FROM stg_stores", conn)
    valid_orders_df = pd.read_sql_query("SELECT * FROM valid_orders", conn)
    valid_order_items_df = pd.read_sql_query("SELECT * FROM valid_order_items", conn)

    logging.info("Source tables loaded for transformation.")

    # Create dimension tables
    dim_customers = create_dim_customers(customers_df)
    dim_products = create_dim_products(products_df)
    dim_stores = create_dim_stores(stores_df)

    logging.info("Dimension tables created.")

    # Create fact table
    fact_sales = create_fact_sales(
        valid_orders_df,
        valid_order_items_df,
        dim_products
    )

    logging.info("Fact table created.")

    # Create date dimension table
    dim_dates = create_dim_dates(fact_sales)

    logging.info("Date dimension table created.")

    # Load final warehouse tables into SQLite
    dim_customers.to_sql("dim_customers", conn, if_exists="replace", index=False)
    dim_products.to_sql("dim_products", conn, if_exists="replace", index=False)
    dim_stores.to_sql("dim_stores", conn, if_exists="replace", index=False)
    dim_dates.to_sql("dim_dates", conn, if_exists="replace", index=False)
    fact_sales.to_sql("fact_sales", conn, if_exists="replace", index=False)

    logging.info("Warehouse tables written to database.")

    logging.info("Transformation Summary:")
    logging.info(f"dim_customers rows: {len(dim_customers)}")
    logging.info(f"dim_products rows: {len(dim_products)}")
    logging.info(f"dim_stores rows: {len(dim_stores)}")
    logging.info(f"dim_dates rows: {len(dim_dates)}")
    logging.info(f"fact_sales rows: {len(fact_sales)}")

    logging.info("Transformation layer completed successfully.")