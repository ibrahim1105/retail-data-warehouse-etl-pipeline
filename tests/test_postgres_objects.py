import sys
from pathlib import Path

from sqlalchemy import text


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"

sys.path.insert(0, str(SRC_DIR))

from database import create_postgres_engine  # noqa: E402


def object_exists(engine, schema_name, object_name, object_type):
    """
    Check whether a table or view exists in PostgreSQL.
    """

    query = text(
        """
        SELECT COUNT(*)
        FROM information_schema.tables
        WHERE table_schema = :schema_name
          AND table_name = :object_name
          AND table_type = :object_type;
        """
    )

    with engine.connect() as connection:
        count = connection.execute(
            query,
            {
                "schema_name": schema_name,
                "object_name": object_name,
                "object_type": object_type,
            },
        ).scalar()

    return count == 1


def test_bronze_tables_exist():
    """
    Check that Bronze tables exist after pipeline execution.
    """

    engine = create_postgres_engine()

    tables = [
        "stg_customers",
        "stg_products",
        "stg_stores",
        "stg_orders",
        "stg_order_items",
    ]

    for table_name in tables:
        assert object_exists(
            engine,
            "bronze",
            table_name,
            "BASE TABLE",
        ), f"Missing Bronze table: {table_name}"


def test_silver_tables_exist():
    """
    Check that Silver valid and rejected tables exist.
    """

    engine = create_postgres_engine()

    tables = [
        "valid_orders",
        "valid_order_items",
        "rejected_orders",
        "rejected_order_items",
    ]

    for table_name in tables:
        assert object_exists(
            engine,
            "silver",
            table_name,
            "BASE TABLE",
        ), f"Missing Silver table: {table_name}"


def test_gold_tables_exist():
    """
    Check that Gold fact and dimension tables exist.
    """

    engine = create_postgres_engine()

    tables = [
        "dim_customers",
        "dim_products",
        "dim_stores",
        "dim_dates",
        "fact_sales",
    ]

    for table_name in tables:
        assert object_exists(
            engine,
            "gold",
            table_name,
            "BASE TABLE",
        ), f"Missing Gold table: {table_name}"


def test_analytics_views_exist():
    """
    Check that analytics views exist.
    """

    engine = create_postgres_engine()

    views = [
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

    for view_name in views:
        assert object_exists(
            engine,
            "analytics",
            view_name,
            "VIEW",
        ), f"Missing analytics view: {view_name}"


def test_data_quality_table_exists():
    """
    Check that the data quality summary table exists.
    """

    engine = create_postgres_engine()

    assert object_exists(
        engine,
        "dq",
        "data_quality_summary",
        "BASE TABLE",
    ), "Missing DQ table: dq.data_quality_summary"