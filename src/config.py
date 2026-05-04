from pathlib import Path


# Base project directory
BASE_DIR = Path(__file__).resolve().parent.parent


# Data directories
RAW_DATA_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DATA_DIR = BASE_DIR / "data" / "processed"


# Database
DATABASE_PATH = BASE_DIR / "retail_dw.db"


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
}