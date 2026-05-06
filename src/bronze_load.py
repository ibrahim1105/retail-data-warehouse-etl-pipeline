import logging
import pandas as pd
from sqlalchemy import text

from config import RAW_DATA_DIR, RAW_TABLES, INCREMENTAL_TABLE_KEYS, BRONZE_SCHEMA
from database import create_postgres_engine


def setup_logging():
    """
    Configure basic logging for the standalone Bronze load.
    """

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s"
    )


def extract_csv(file_path):
    """
    Read a raw CSV file into a pandas DataFrame.
    """

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    df = pd.read_csv(file_path)

    return df


def postgres_table_exists(engine, schema_name, table_name):
    """
    Check whether a table exists in a PostgreSQL schema.
    """

    query = text(
        """
        SELECT EXISTS (
            SELECT 1
            FROM information_schema.tables
            WHERE table_schema = :schema_name
              AND table_name = :table_name
        );
        """
    )

    with engine.connect() as connection:
        result = connection.execute(
            query,
            {
                "schema_name": schema_name,
                "table_name": table_name,
            }
        )

        return result.scalar()


def ensure_schema_exists(engine, schema_name):
    """
    Create the schema if it does not already exist.
    """

    with engine.begin() as connection:
        connection.execute(
            text(f"CREATE SCHEMA IF NOT EXISTS {schema_name};")
        )


def load_full_refresh(df, engine, schema_name, table_name):
    """
    Load a table using full refresh.
    Existing table is replaced.
    """

    df.to_sql(
        table_name,
        engine,
        schema=schema_name,
        if_exists="replace",
        index=False
    )

    logging.info(f"Full refresh completed for {schema_name}.{table_name}")

    return len(df)


def load_incremental(df, engine, schema_name, table_name, primary_key):
    """
    Load a table incrementally using the primary key.

    If table does not exist, load all rows.
    If table exists, append only rows whose primary key is new.
    """

    table_exists = postgres_table_exists(engine, schema_name, table_name)

    if not table_exists:
        df.to_sql(
            table_name,
            engine,
            schema=schema_name,
            if_exists="replace",
            index=False
        )

        logging.info(f"Initial incremental table created: {schema_name}.{table_name}")

        return len(df)

    existing_keys_query = f"""
        SELECT {primary_key}
        FROM {schema_name}.{table_name};
    """

    existing_keys_df = pd.read_sql_query(existing_keys_query, engine)

    existing_keys = set(existing_keys_df[primary_key].astype(str))

    df[primary_key] = df[primary_key].astype(str)

    new_rows_df = df[~df[primary_key].isin(existing_keys)].copy()

    if new_rows_df.empty:
        logging.info(f"No new rows found for incremental table: {schema_name}.{table_name}")
        return 0

    new_rows_df.to_sql(
        table_name,
        engine,
        schema=schema_name,
        if_exists="append",
        index=False
    )

    logging.info(f"Incremental load completed for {schema_name}.{table_name}")

    return len(new_rows_df)


def load_to_bronze(df, engine, table_name):
    """
    Load DataFrame into PostgreSQL Bronze schema.

    Master/reference tables use full refresh.
    Transaction tables use incremental load.
    """

    if table_name in INCREMENTAL_TABLE_KEYS:
        primary_key = INCREMENTAL_TABLE_KEYS[table_name]

        rows_loaded = load_incremental(
            df=df,
            engine=engine,
            schema_name=BRONZE_SCHEMA,
            table_name=table_name,
            primary_key=primary_key
        )

        return rows_loaded

    rows_loaded = load_full_refresh(
        df=df,
        engine=engine,
        schema_name=BRONZE_SCHEMA,
        table_name=table_name
    )

    return rows_loaded


def run_bronze_load():
    """
    Load raw CSV files into PostgreSQL Bronze schema.
    """

    setup_logging()

    logging.info("Starting PostgreSQL Bronze load.")
    logging.info(f"Raw data directory: {RAW_DATA_DIR}")
    logging.info(f"Target schema: {BRONZE_SCHEMA}")

    engine = create_postgres_engine()

    ensure_schema_exists(engine, BRONZE_SCHEMA)

    for file_name, table_name in RAW_TABLES.items():
        file_path = RAW_DATA_DIR / file_name

        logging.info(f"Reading raw file: {file_name}")

        df = extract_csv(file_path)

        logging.info(f"Rows extracted from {file_name}: {len(df):,}")

        rows_loaded = load_to_bronze(df, engine, table_name)

        logging.info(
            f"Rows loaded into {BRONZE_SCHEMA}.{table_name}: {rows_loaded:,}"
        )

    logging.info("PostgreSQL Bronze load completed successfully.")


if __name__ == "__main__":
    run_bronze_load()