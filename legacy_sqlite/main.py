import logging
import pandas as pd
import sqlite3

from config import (
    RAW_DATA_DIR,
    DATABASE_PATH,
    LOG_FILE_PATH,
    RAW_TABLES,
    INCREMENTAL_TABLE_KEYS,
)
from validate import run_validation
from transform import run_transformations
from data_quality import run_data_quality_checks
from sql_views import run_sql_views
from analytics import run_analytics

def setup_logging():
    """
    Configure logging for the pipeline.
    Logs will be written to both the terminal and logs/pipeline.log.
    """

    LOG_FILE_PATH.parent.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[
            logging.FileHandler(LOG_FILE_PATH),
            logging.StreamHandler()
        ]
    )


def create_database_connection():
    """
    Create a connection to the SQLite database.
    If the database does not exist, SQLite creates it automatically.
    """
    logging.info("Creating database connection.")
    conn = sqlite3.connect(DATABASE_PATH)
    logging.info(f"Database connection created: {DATABASE_PATH}")
    return conn


def extract_csv(file_path):
    """
    Read a CSV file and return it as a pandas DataFrame.
    """

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    df = pd.read_csv(file_path)
    return df

def table_exists(conn, table_name):
    """
    Check whether a table already exists in SQLite.
    """

    query = """
    SELECT name
    FROM sqlite_master
    WHERE type = 'table'
      AND name = ?;
    """

    result = pd.read_sql_query(query, conn, params=(table_name,))

    return not result.empty

def load_to_staging(df, table_name, conn):
    """
    Load a DataFrame into a SQLite staging table.

    Master/reference tables are fully refreshed.
    Transaction tables are loaded incrementally.
    """

    # Full refresh for master/reference tables
    if table_name not in INCREMENTAL_TABLE_KEYS:
        df.to_sql(table_name, conn, if_exists="replace", index=False)

        logging.info(f"Full refresh completed for table: {table_name}")

        return len(df)

    # Incremental load for transaction tables
    primary_key = INCREMENTAL_TABLE_KEYS[table_name]

    # If the incremental table does not exist yet, create it and load all rows
    if not table_exists(conn, table_name):
        df.to_sql(table_name, conn, if_exists="replace", index=False)

        logging.info(f"Initial incremental table created: {table_name}")

        return len(df)

    # Read existing primary keys from the database table
    existing_keys_query = f"SELECT {primary_key} FROM {table_name};"

    existing_keys_df = pd.read_sql_query(existing_keys_query, conn)

    existing_keys = set(existing_keys_df[primary_key].astype(str))

    # Convert incoming primary key to string for safe comparison
    df[primary_key] = df[primary_key].astype(str)

    # Keep only records whose primary key does not already exist
    new_rows_df = df[~df[primary_key].isin(existing_keys)].copy()

    if new_rows_df.empty:
        logging.info(f"No new rows found for incremental table: {table_name}")
        return 0

    # Append only new rows
    new_rows_df.to_sql(table_name, conn, if_exists="append", index=False)

    logging.info(f"Incremental load completed for table: {table_name}")

    return len(new_rows_df)

def run_pipeline():
    """
    Extract raw CSV files, load them into staging tables,
    validate the data, create warehouse tables, and run analytics.
    """

    setup_logging()

    logging.info("==================================================")
    logging.info("Pipeline started.")
    logging.info(f"Raw data folder: {RAW_DATA_DIR}")
    logging.info(f"Database path: {DATABASE_PATH}")

    conn = None

    try:
        conn = create_database_connection()

        for file_name, table_name in RAW_TABLES.items():
            file_path = RAW_DATA_DIR / file_name

            logging.info(f"Reading file: {file_name}")

            df = extract_csv(file_path)

            logging.info(f"Rows extracted from {file_name}: {len(df)}")

            rows_loaded = load_to_staging(df, table_name, conn)

            logging.info(f"Rows loaded into staging table {table_name}: {rows_loaded}"
)

        logging.info("Starting validation step.")
        run_validation(conn)
        logging.info("Validation step completed.")

        logging.info("Starting transformation step.")
        run_transformations(conn)
        logging.info("Transformation step completed.")

        logging.info("Starting data quality step.")
        run_data_quality_checks(conn)
        logging.info("Data quality step completed.")

        logging.info("Starting SQL views step.")
        run_sql_views(conn)
        logging.info("SQL views step completed.")

        logging.info("Starting analytics step.")
        run_analytics(conn)
        logging.info("Analytics step completed.")

        logging.info("Pipeline completed successfully.")

    except FileNotFoundError as e:
        logging.error("Pipeline failed because a required file was missing.")
        logging.error(e)
        raise

    except sqlite3.DatabaseError as e:
        logging.error("Pipeline failed because of a database error.")
        logging.error(e)
        raise

    except Exception as e:
        logging.error("Pipeline failed because of an unexpected error.")
        logging.exception(e)
        raise

    finally:
        if conn is not None:
            conn.close()
            logging.info("Database connection closed.")

        logging.info("Pipeline finished.")
        logging.info("==================================================")


if __name__ == "__main__":
    run_pipeline()