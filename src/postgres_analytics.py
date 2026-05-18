import logging
import pandas as pd

from config import PROCESSED_DATA_DIR, ANALYTICS_OUTPUT_FILES, ANALYTICS_SCHEMA
from database import create_postgres_engine


def setup_logging():
    """
    Configure basic logging for standalone PostgreSQL analytics export.
    """

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s"
    )


def export_view_to_csv(engine, view_name, output_file_name, order_by=None):
    """
    Export a PostgreSQL analytics view to a CSV file.
    """

    query = f"SELECT * FROM {ANALYTICS_SCHEMA}.{view_name}"

    if order_by:
        query += f" ORDER BY {order_by}"

    query += ";"

    logging.info(f"Exporting {ANALYTICS_SCHEMA}.{view_name} to {output_file_name}")

    df = pd.read_sql_query(query, engine)

    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)

    output_path = PROCESSED_DATA_DIR / output_file_name

    df.to_csv(output_path, index=False)

    logging.info(f"Saved {len(df):,} rows to {output_path}")

    return df

def export_schema_object_to_csv(engine, schema_name, object_name, output_file_name, order_by=None):
    """
    Export any PostgreSQL table or view from any schema to a CSV file.
    """

    query = f"SELECT * FROM {schema_name}.{object_name}"

    if order_by:
        query += f" ORDER BY {order_by}"

    query += ";"

    logging.info(f"Exporting {schema_name}.{object_name} to {output_file_name}")

    df = pd.read_sql_query(query, engine)

    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)

    output_path = PROCESSED_DATA_DIR / output_file_name

    df.to_csv(output_path, index=False)

    logging.info(f"Saved {len(df):,} rows to {output_path}")

    return df

def run_postgres_analytics_exports():
    """
    Export PostgreSQL analytics views to CSV files for dashboard/reporting.
    """

    setup_logging()

    logging.info("Starting PostgreSQL analytics export layer.")

    engine = create_postgres_engine()

    export_view_to_csv(
        engine,
        "vw_total_revenue",
        ANALYTICS_OUTPUT_FILES["total_revenue"]
    )

    export_view_to_csv(
        engine,
        "vw_average_order_value",
        ANALYTICS_OUTPUT_FILES["average_order_value"]
    )

    export_view_to_csv(
        engine,
        "vw_revenue_by_product",
        ANALYTICS_OUTPUT_FILES["revenue_by_product"],
        order_by="total_revenue DESC"
    )

    export_view_to_csv(
        engine,
        "vw_revenue_by_category",
        ANALYTICS_OUTPUT_FILES["revenue_by_category"],
        order_by="total_revenue DESC"
    )

    export_view_to_csv(
        engine,
        "vw_revenue_by_store",
        ANALYTICS_OUTPUT_FILES["revenue_by_store"],
        order_by="total_revenue DESC"
    )

    export_view_to_csv(
        engine,
        "vw_top_customers",
        ANALYTICS_OUTPUT_FILES["top_customers"],
        order_by="total_spent DESC"
    )

    export_view_to_csv(
        engine,
        "vw_monthly_revenue",
        ANALYTICS_OUTPUT_FILES["monthly_revenue"],
        order_by="year, month"
    )

    export_view_to_csv(
        engine,
        "vw_payment_method_revenue",
        ANALYTICS_OUTPUT_FILES["revenue_by_payment_method"],
        order_by="total_revenue DESC"
    )

    export_view_to_csv(
        engine,
        "vw_gold_summary",
        "gold_summary.csv"
    )

    export_view_to_csv(
        engine,
        "vw_reconciliation_summary",
        "reconciliation_summary.csv"
    )

    export_schema_object_to_csv(
    engine,
    "dq",
    "vw_latest_reconciliation_audit",
    "latest_reconciliation_audit.csv",
    order_by="audit_id"
    )

    export_schema_object_to_csv(
    engine,
    "dq",
    "vw_reconciliation_audit_summary",
    "reconciliation_audit_summary.csv",
    order_by="entity_name, reconciliation_status"
    )

    export_schema_object_to_csv(
    engine,
    "dq",
    "pipeline_reconciliation_audit",
    "reconciliation_audit_history.csv",
    order_by="audit_timestamp DESC, audit_id DESC"
    )

    export_schema_object_to_csv(
    engine,
    "gold",
    "dim_customers_scd2",
    "dim_customers_scd2.csv",
    order_by="customer_id, effective_from"
    )

    logging.info("PostgreSQL analytics export layer completed successfully.")


if __name__ == "__main__":
    run_postgres_analytics_exports()