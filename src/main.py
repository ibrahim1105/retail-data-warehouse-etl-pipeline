import logging
import pandas as pd
import sqlite3

from config import RAW_DATA_DIR, DATABASE_PATH, LOG_FILE_PATH, RAW_TABLES
from validate import run_validation
from transform import run_transformations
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


def load_to_staging(df, table_name, conn):
    """
    Load a DataFrame into a SQLite staging table.
    If the table already exists, replace it.
    """
    df.to_sql(table_name, conn, if_exists="replace", index=False)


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

            load_to_staging(df, table_name, conn)

            logging.info(f"Loaded data into staging table: {table_name}")

        logging.info("Starting validation step.")
        run_validation(conn)
        logging.info("Validation step completed.")

        logging.info("Starting transformation step.")
        run_transformations(conn)
        logging.info("Transformation step completed.")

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