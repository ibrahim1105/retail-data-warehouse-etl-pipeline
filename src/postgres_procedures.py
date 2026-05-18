import logging

from sqlalchemy import text

from config import SQL_DIR
from database import create_postgres_engine


def setup_logging():
    """
    Configure logging for PostgreSQL stored procedure execution.
    """

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s"
    )


def execute_sql_file(engine, sql_file_path):
    """
    Execute a SQL file in PostgreSQL.
    """

    if not sql_file_path.exists():
        raise FileNotFoundError(f"SQL file not found: {sql_file_path}")

    logging.info(f"Executing SQL file: {sql_file_path}")

    with open(sql_file_path, "r", encoding="utf-8") as sql_file:
        sql_script = sql_file.read()

    with engine.begin() as connection:
        connection.execute(text(sql_script))

    logging.info("SQL file executed successfully.")


def call_reconciliation_audit_procedure(engine):
    """
    Call the stored procedure that writes reconciliation results
    into the audit table.
    """

    logging.info("Calling reconciliation audit stored procedure.")

    with engine.begin() as connection:
        connection.execute(
            text("CALL dq.refresh_pipeline_reconciliation_audit();")
        )

    logging.info("Reconciliation audit stored procedure completed successfully.")


def run_postgres_procedures():
    """
    Create PostgreSQL stored procedures and run reconciliation audit procedure.
    """

    setup_logging()

    logging.info("Starting PostgreSQL stored procedure step.")

    engine = create_postgres_engine()

    sql_file_path = SQL_DIR / "postgres_stored_procedures.sql"

    execute_sql_file(engine, sql_file_path)

    call_reconciliation_audit_procedure(engine)

    logging.info("PostgreSQL stored procedure step completed successfully.")


if __name__ == "__main__":
    run_postgres_procedures()