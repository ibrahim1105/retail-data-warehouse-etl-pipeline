import os
from pathlib import Path

# Base project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Data directories
RAW_DATA_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DATA_DIR = BASE_DIR / "data" / "processed"
SQL_DIR = BASE_DIR / "sql"

# Database
DATABASE_PATH = BASE_DIR / "retail_dw.db"

# Database engine selection
# Options: "sqlite" or "postgres"
DB_TYPE = "sqlite"


# PostgreSQL connection settings
POSTGRES_CONFIG = {
    "host": os.getenv("POSTGRES_HOST", "localhost"),
    "port": int(os.getenv("POSTGRES_PORT", 5432)),
    "database": os.getenv("POSTGRES_DB", "retail_dw"),
    "user": os.getenv("POSTGRES_USER", "postgres"),
    "password": os.getenv("POSTGRES_PASSWORD", ""),
}

# Logs
LOG_FILE_PATH = BASE_DIR / "logs" / "pipeline.log"


# Raw files and their staging table names
RAW_TABLES = {
    "customers.csv": "stg_customers",
    "products.csv": "stg_products",
    "stores.csv": "stg_stores",
    "orders.csv": "stg_orders",
    "order_items.csv": "stg_order_items",
}

# Tables that should be loaded incrementally.
# Key = staging table name
# Value = primary key column used to detect new records

INCREMENTAL_TABLE_KEYS = {
    "stg_orders": "order_id",
    "stg_order_items": "order_item_id",
}

# PostgreSQL schema names
BRONZE_SCHEMA = "bronze"
SILVER_SCHEMA = "silver"
GOLD_SCHEMA = "gold"
ANALYTICS_SCHEMA = "analytics"
DQ_SCHEMA = "dq"

# API ingestion settings
EXCHANGE_RATE_API_URL = "https://open.er-api.com/v6/latest"
BASE_CURRENCY = "AED"
TARGET_CURRENCIES = ["USD", "GBP", "INR", "EUR"]

# Final warehouse tables
WAREHOUSE_TABLES = {
    "dim_customers": "dim_customers",
    "dim_products": "dim_products",
    "dim_stores": "dim_stores",
    "dim_dates": "dim_dates",
    "fact_sales": "fact_sales",
}


# Analytics output files
ANALYTICS_OUTPUT_FILES = {
    "total_revenue": "total_revenue.csv",
    "revenue_by_product": "revenue_by_product.csv",
    "revenue_by_category": "revenue_by_category.csv",
    "revenue_by_store": "revenue_by_store.csv",
    "top_customers": "top_customers.csv",
    "monthly_revenue": "monthly_revenue.csv",
    "revenue_by_payment_method": "revenue_by_payment_method.csv",
    "average_order_value": "average_order_value.csv",
    "data_quality_summary": "data_quality_summary.csv",
}