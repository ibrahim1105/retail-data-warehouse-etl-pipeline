"""
Data contracts for raw source files.

A data contract defines the expected structure and basic rules
for each incoming source file.
"""


RAW_DATA_CONTRACTS = {
    "customers.csv": {
        "required_columns": [
            "customer_id",
            "customer_name",
            "email",
            "city",
            "country",
            "signup_date",
        ],
        "primary_key": "customer_id",
        "date_columns": ["signup_date"],
        "numeric_columns": [],
        "critical_columns": [
            "customer_id",
            "customer_name",
            "email",
        ],
    },

    "products.csv": {
        "required_columns": [
            "product_id",
            "product_name",
            "category",
            "unit_price",
        ],
        "primary_key": "product_id",
        "date_columns": [],
        "numeric_columns": ["unit_price"],
        "critical_columns": [
            "product_id",
            "product_name",
            "category",
            "unit_price",
        ],
    },

    "stores.csv": {
        "required_columns": [
            "store_id",
            "store_name",
            "city",
            "country",
        ],
        "primary_key": "store_id",
        "date_columns": [],
        "numeric_columns": [],
        "critical_columns": [
            "store_id",
            "store_name",
        ],
    },

    "orders.csv": {
        "required_columns": [
            "order_id",
            "customer_id",
            "store_id",
            "order_date",
            "payment_method",
        ],
        "primary_key": "order_id",
        "date_columns": ["order_date"],
        "numeric_columns": [],
        "critical_columns": [
            "order_id",
            "customer_id",
            "store_id",
        ],
    },

    "order_items.csv": {
        "required_columns": [
            "order_item_id",
            "order_id",
            "product_id",
            "quantity",
        ],
        "primary_key": "order_item_id",
        "date_columns": [],
        "numeric_columns": ["quantity"],
        "critical_columns": [
            "order_item_id",
            "order_id",
            "product_id",
            "quantity",
        ],
    },
}