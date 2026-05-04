import logging
import pandas as pd


def validate_orders(orders_df, customers_df, stores_df):
    """
    Validate orders data.
    Returns valid orders and rejected orders.
    """

    rejected_orders = []

    # Check missing order_date
    missing_dates = orders_df[
        orders_df["order_date"].isna()
        | (orders_df["order_date"].astype(str).str.strip() == "")
    ]

    if not missing_dates.empty:
        temp = missing_dates.copy()
        temp["rejection_reason"] = "Missing order_date"
        rejected_orders.append(temp)
        logging.warning(f"Rejected orders with missing order_date: {len(temp)}")

    # Check invalid customer_id
    valid_customer_ids = set(customers_df["customer_id"])
    invalid_customers = orders_df[
        ~orders_df["customer_id"].isin(valid_customer_ids)
    ]

    if not invalid_customers.empty:
        temp = invalid_customers.copy()
        temp["rejection_reason"] = "Invalid customer_id"
        rejected_orders.append(temp)
        logging.warning(f"Rejected orders with invalid customer_id: {len(temp)}")

    # Check invalid store_id
    valid_store_ids = set(stores_df["store_id"])
    invalid_stores = orders_df[
        ~orders_df["store_id"].isin(valid_store_ids)
    ]

    if not invalid_stores.empty:
        temp = invalid_stores.copy()
        temp["rejection_reason"] = "Invalid store_id"
        rejected_orders.append(temp)
        logging.warning(f"Rejected orders with invalid store_id: {len(temp)}")

    # Combine all rejected order rows
    if rejected_orders:
        rejected_orders_df = pd.concat(rejected_orders, ignore_index=True)
        rejected_order_ids = set(rejected_orders_df["order_id"])
    else:
        rejected_orders_df = pd.DataFrame()
        rejected_order_ids = set()

    # Valid orders are orders that were not rejected
    valid_orders_df = orders_df[
        ~orders_df["order_id"].isin(rejected_order_ids)
    ].copy()

    return valid_orders_df, rejected_orders_df


def validate_order_items(order_items_df, valid_orders_df, products_df):
    """
    Validate order items data.
    Returns valid order items and rejected order items.
    """

    rejected_items = []

    # Check invalid order_id
    valid_order_ids = set(valid_orders_df["order_id"])
    invalid_orders = order_items_df[
        ~order_items_df["order_id"].isin(valid_order_ids)
    ]

    if not invalid_orders.empty:
        temp = invalid_orders.copy()
        temp["rejection_reason"] = "Invalid order_id"
        rejected_items.append(temp)
        logging.warning(f"Rejected order items with invalid order_id: {len(temp)}")

    # Check invalid product_id
    valid_product_ids = set(products_df["product_id"])
    invalid_products = order_items_df[
        ~order_items_df["product_id"].isin(valid_product_ids)
    ]

    if not invalid_products.empty:
        temp = invalid_products.copy()
        temp["rejection_reason"] = "Invalid product_id"
        rejected_items.append(temp)
        logging.warning(f"Rejected order items with invalid product_id: {len(temp)}")

    # Check invalid quantity
    quantity_numeric = pd.to_numeric(order_items_df["quantity"], errors="coerce")

    invalid_quantity = order_items_df[
        quantity_numeric.isna() | (quantity_numeric <= 0)
    ]

    if not invalid_quantity.empty:
        temp = invalid_quantity.copy()
        temp["rejection_reason"] = "Invalid quantity"
        rejected_items.append(temp)
        logging.warning(f"Rejected order items with invalid quantity: {len(temp)}")

    # Combine all rejected item rows
    if rejected_items:
        rejected_items_df = pd.concat(rejected_items, ignore_index=True)
        rejected_item_ids = set(rejected_items_df["order_item_id"])
    else:
        rejected_items_df = pd.DataFrame()
        rejected_item_ids = set()

    # Valid order items are items that were not rejected
    valid_order_items_df = order_items_df[
        ~order_items_df["order_item_id"].isin(rejected_item_ids)
    ].copy()

    return valid_order_items_df, rejected_items_df


def run_validation(conn):
    """
    Read staging tables, validate them, and save valid/rejected records.
    """

    logging.info("Starting validation checks.")

    customers_df = pd.read_sql_query("SELECT * FROM stg_customers", conn)
    products_df = pd.read_sql_query("SELECT * FROM stg_products", conn)
    stores_df = pd.read_sql_query("SELECT * FROM stg_stores", conn)
    orders_df = pd.read_sql_query("SELECT * FROM stg_orders", conn)
    order_items_df = pd.read_sql_query("SELECT * FROM stg_order_items", conn)

    logging.info("Staging tables loaded for validation.")

    valid_orders_df, rejected_orders_df = validate_orders(
        orders_df,
        customers_df,
        stores_df
    )

    valid_order_items_df, rejected_order_items_df = validate_order_items(
        order_items_df,
        valid_orders_df,
        products_df
    )

    # Save validation results into database
    valid_orders_df.to_sql("valid_orders", conn, if_exists="replace", index=False)
    valid_order_items_df.to_sql("valid_order_items", conn, if_exists="replace", index=False)

    rejected_orders_df.to_sql("rejected_orders", conn, if_exists="replace", index=False)
    rejected_order_items_df.to_sql("rejected_order_items", conn, if_exists="replace", index=False)

    logging.info("Validation output tables written to database.")

    logging.info("Validation Summary:")
    logging.info(f"Total orders: {len(orders_df)}")
    logging.info(f"Valid orders: {len(valid_orders_df)}")
    logging.info(f"Rejected orders: {len(rejected_orders_df)}")

    logging.info(f"Total order items: {len(order_items_df)}")
    logging.info(f"Valid order items: {len(valid_order_items_df)}")
    logging.info(f"Rejected order items: {len(rejected_order_items_df)}")

    if not rejected_orders_df.empty:
        logging.warning("Rejected Orders:")
        logging.warning(
            "\n"
            + rejected_orders_df[
                ["order_id", "customer_id", "store_id", "order_date", "rejection_reason"]
            ].to_string(index=False)
        )

    if not rejected_order_items_df.empty:
        logging.warning("Rejected Order Items:")
        logging.warning(
            "\n"
            + rejected_order_items_df[
                ["order_item_id", "order_id", "product_id", "quantity", "rejection_reason"]
            ].to_string(index=False)
        )

    logging.info("Validation checks completed successfully.")