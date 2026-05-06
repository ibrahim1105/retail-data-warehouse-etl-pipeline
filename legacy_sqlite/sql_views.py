import logging

from config import SQL_DIR


def run_sql_views(conn):
    """
    Execute SQL scripts that create reporting and reconciliation views.
    """

    logging.info("Starting SQL views creation step.")

    sql_file_path = SQL_DIR / "create_views.sql"

    if not sql_file_path.exists():
        raise FileNotFoundError(f"SQL file not found: {sql_file_path}")

    with open(sql_file_path, "r", encoding="utf-8") as sql_file:
        sql_script = sql_file.read()

    conn.executescript(sql_script)

    logging.info(f"SQL views created successfully using: {sql_file_path}")