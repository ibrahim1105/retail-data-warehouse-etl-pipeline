import logging

from sqlalchemy import text

from config import SQL_DIR, ANALYTICS_SCHEMA
from database import create_postgres_engine


def setup_logging():
    """
    Configure basic logging for standalone SQL view creation.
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


def run_postgres_sql_views():
    """
    Execute PostgreSQL SQL script to create analytics and reconciliation views.
    """

    setup_logging()

    logging.info("Starting PostgreSQL SQL views creation step.")

    engine = create_postgres_engine()

    ensure_schema_exists(engine, ANALYTICS_SCHEMA)

    sql_file_path = SQL_DIR / "postgres_create_views.sql"

    if not sql_file_path.exists():
        raise FileNotFoundError(f"SQL file not found: {sql_file_path}")

    with open(sql_file_path, "r", encoding="utf-8") as sql_file:
        sql_script = sql_file.read()

    with engine.begin() as connection:
        connection.execute(text(sql_script))

    logging.info(f"PostgreSQL SQL views created using: {sql_file_path}")
    logging.info("PostgreSQL SQL views creation step completed successfully.")


if __name__ == "__main__":
    run_postgres_sql_views()