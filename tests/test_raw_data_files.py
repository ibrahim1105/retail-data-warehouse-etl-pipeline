from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"


def test_raw_data_files_exist():
    """
    Check that all required raw input CSV files exist.
    """

    required_files = [
        "customers.csv",
        "products.csv",
        "stores.csv",
        "orders.csv",
        "order_items.csv",
    ]

    for file_name in required_files:
        file_path = RAW_DATA_DIR / file_name
        assert file_path.exists(), f"Missing raw data file: {file_name}"


def test_raw_data_files_are_not_empty():
    """
    Check that raw CSV files contain data.
    """

    required_files = [
        "customers.csv",
        "products.csv",
        "stores.csv",
        "orders.csv",
        "order_items.csv",
    ]

    for file_name in required_files:
        file_path = RAW_DATA_DIR / file_name
        df = pd.read_csv(file_path)
        assert len(df) > 0, f"Raw data file is empty: {file_name}"


def test_raw_data_required_columns_exist():
    """
    Check that raw CSV files contain expected columns.
    """

    expected_columns = {
        "customers.csv": [
            "customer_id",
            "customer_name",
            "email",
            "city",
            "country",
            "signup_date",
        ],
        "products.csv": [
            "product_id",
            "product_name",
            "category",
            "unit_price",
        ],
        "stores.csv": [
            "store_id",
            "store_name",
            "city",
            "country",
        ],
        "orders.csv": [
            "order_id",
            "customer_id",
            "store_id",
            "order_date",
            "payment_method",
        ],
        "order_items.csv": [
            "order_item_id",
            "order_id",
            "product_id",
            "quantity",
        ],
    }

    for file_name, columns in expected_columns.items():
        file_path = RAW_DATA_DIR / file_name
        df = pd.read_csv(file_path)

        for column in columns:
            assert column in df.columns, f"Missing column {column} in {file_name}"