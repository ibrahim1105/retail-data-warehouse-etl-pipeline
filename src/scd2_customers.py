import hashlib
import logging
from datetime import datetime, timezone

import pandas as pd
from sqlalchemy import text

from config import BRONZE_SCHEMA, GOLD_SCHEMA
from database import create_postgres_engine


def setup_logging():
    """
    Configure logging for SCD Type 2 customer dimension processing.
    """

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s"
    )


def ensure_schema_exists(engine, schema_name):
    """
    Create PostgreSQL schema if it does not already exist.
    """

    with engine.begin() as connection:
        connection.execute(
            text(f"CREATE SCHEMA IF NOT EXISTS {schema_name};")
        )


def create_scd2_table_if_not_exists(engine):
    """
    Create the SCD Type 2 customer dimension table if it does not exist.
    """

    create_table_sql = f"""
    CREATE TABLE IF NOT EXISTS {GOLD_SCHEMA}.dim_customers_scd2 (
        customer_sk BIGSERIAL PRIMARY KEY,
        customer_id TEXT NOT NULL,
        customer_name TEXT,
        email TEXT,
        city TEXT,
        country TEXT,
        signup_date DATE,
        effective_from TIMESTAMP NOT NULL,
        effective_to TIMESTAMP,
        is_current BOOLEAN NOT NULL,
        record_hash TEXT NOT NULL,
        created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
    );
    """

    create_index_sql = f"""
    CREATE INDEX IF NOT EXISTS idx_dim_customers_scd2_customer_id
    ON {GOLD_SCHEMA}.dim_customers_scd2 (customer_id);
    """

    create_current_index_sql = f"""
    CREATE INDEX IF NOT EXISTS idx_dim_customers_scd2_current
    ON {GOLD_SCHEMA}.dim_customers_scd2 (customer_id, is_current);
    """

    with engine.begin() as connection:
        connection.execute(text(create_table_sql))
        connection.execute(text(create_index_sql))
        connection.execute(text(create_current_index_sql))

    logging.info(f"Ensured table exists: {GOLD_SCHEMA}.dim_customers_scd2")


def read_bronze_customers(engine):
    """
    Read customer records from Bronze.
    """

    query = f"""
    SELECT
        customer_id,
        customer_name,
        email,
        city,
        country,
        signup_date
    FROM {BRONZE_SCHEMA}.stg_customers;
    """

    return pd.read_sql_query(query, engine)


def read_current_scd2_customers(engine):
    """
    Read current records from the SCD Type 2 customer dimension.
    """

    query = f"""
    SELECT
        customer_sk,
        customer_id,
        customer_name,
        email,
        city,
        country,
        signup_date,
        effective_from,
        effective_to,
        is_current,
        record_hash
    FROM {GOLD_SCHEMA}.dim_customers_scd2
    WHERE is_current = TRUE;
    """

    return pd.read_sql_query(query, engine)


def clean_customers(customers_df):
    """
    Clean and standardise customer data before SCD comparison.
    """

    customers = customers_df.copy()

    customers["customer_id"] = customers["customer_id"].astype(str).str.strip()

    customers["customer_name"] = (
        customers["customer_name"]
        .astype(str)
        .str.strip()
        .str.title()
    )

    customers["email"] = (
        customers["email"]
        .astype(str)
        .str.strip()
        .str.lower()
    )

    customers["city"] = (
        customers["city"]
        .astype(str)
        .str.strip()
        .str.title()
    )

    customers["country"] = (
        customers["country"]
        .astype(str)
        .str.strip()
        .str.upper()
    )

    customers["signup_date"] = pd.to_datetime(
        customers["signup_date"],
        errors="coerce"
    ).dt.date

    customers = customers.drop_duplicates(
        subset=["customer_id"],
        keep="first"
    )

    return customers


def create_record_hash(row):
    """
    Create a hash value from customer descriptive columns.

    If any tracked attribute changes, the hash will change.
    """

    tracked_values = [
        str(row.get("customer_name", "")),
        str(row.get("email", "")),
        str(row.get("city", "")),
        str(row.get("country", "")),
        str(row.get("signup_date", "")),
    ]

    joined_values = "|".join(tracked_values)

    return hashlib.md5(joined_values.encode("utf-8")).hexdigest()


def add_record_hash(customers_df):
    """
    Add record_hash column to customer DataFrame.
    """

    customers = customers_df.copy()

    customers["record_hash"] = customers.apply(
        create_record_hash,
        axis=1
    )

    return customers


def identify_new_and_changed_customers(incoming_df, current_scd2_df):
    """
    Compare incoming customer records against current SCD2 records.

    Returns:
        new_customers_df
        changed_customers_df
    """

    if current_scd2_df.empty:
        logging.info("SCD2 table is empty. All incoming customers are new.")
        return incoming_df.copy(), pd.DataFrame(columns=incoming_df.columns)

    current_lookup = current_scd2_df[
        ["customer_id", "record_hash"]
    ].copy()

    comparison_df = incoming_df.merge(
        current_lookup,
        on="customer_id",
        how="left",
        suffixes=("", "_current")
    )

    new_customers_df = comparison_df[
        comparison_df["record_hash_current"].isna()
    ].copy()

    changed_customers_df = comparison_df[
        comparison_df["record_hash_current"].notna()
        & (comparison_df["record_hash"] != comparison_df["record_hash_current"])
    ].copy()

    columns_to_keep = incoming_df.columns.tolist()

    new_customers_df = new_customers_df[columns_to_keep]
    changed_customers_df = changed_customers_df[columns_to_keep]

    logging.info(f"New customers identified: {len(new_customers_df):,}")
    logging.info(f"Changed customers identified: {len(changed_customers_df):,}")

    return new_customers_df, changed_customers_df


def close_current_records(engine, changed_customers_df, effective_timestamp):
    """
    Close existing current SCD2 records for changed customers.
    """

    if changed_customers_df.empty:
        logging.info("No changed customer records to close.")
        return

    changed_customer_ids = changed_customers_df["customer_id"].tolist()

    update_sql = text(
        f"""
        UPDATE {GOLD_SCHEMA}.dim_customers_scd2
        SET
            effective_to = :effective_to,
            is_current = FALSE,
            updated_at = :updated_at
        WHERE customer_id = ANY(:customer_ids)
          AND is_current = TRUE;
        """
    )

    with engine.begin() as connection:
        connection.execute(
            update_sql,
            {
                "effective_to": effective_timestamp,
                "updated_at": effective_timestamp,
                "customer_ids": changed_customer_ids,
            }
        )

    logging.info(f"Closed current records for {len(changed_customer_ids):,} changed customers.")


def insert_scd2_records(engine, customers_df, effective_timestamp):
    """
    Insert new current SCD2 records.
    """

    if customers_df.empty:
        logging.info("No SCD2 records to insert.")
        return

    records_to_insert = customers_df.copy()

    records_to_insert["effective_from"] = effective_timestamp
    records_to_insert["effective_to"] = None
    records_to_insert["is_current"] = True
    records_to_insert["created_at"] = effective_timestamp
    records_to_insert["updated_at"] = effective_timestamp

    records_to_insert = records_to_insert[
        [
            "customer_id",
            "customer_name",
            "email",
            "city",
            "country",
            "signup_date",
            "effective_from",
            "effective_to",
            "is_current",
            "record_hash",
            "created_at",
            "updated_at",
        ]
    ]

    records_to_insert.to_sql(
        "dim_customers_scd2",
        engine,
        schema=GOLD_SCHEMA,
        if_exists="append",
        index=False
    )

    logging.info(f"Inserted {len(records_to_insert):,} SCD2 customer records.")


def run_scd2_customer_load():
    """
    Run SCD Type 2 processing for customer dimension.
    """

    setup_logging()

    logging.info("Starting SCD Type 2 customer dimension processing.")

    engine = create_postgres_engine()

    ensure_schema_exists(engine, GOLD_SCHEMA)

    create_scd2_table_if_not_exists(engine)

    bronze_customers_df = read_bronze_customers(engine)

    logging.info(f"Bronze customer rows read: {len(bronze_customers_df):,}")

    cleaned_customers_df = clean_customers(bronze_customers_df)

    logging.info(f"Cleaned customer rows after deduplication: {len(cleaned_customers_df):,}")

    incoming_customers_df = add_record_hash(cleaned_customers_df)

    current_scd2_df = read_current_scd2_customers(engine)

    logging.info(f"Current SCD2 customer rows read: {len(current_scd2_df):,}")

    new_customers_df, changed_customers_df = identify_new_and_changed_customers(
        incoming_df=incoming_customers_df,
        current_scd2_df=current_scd2_df
    )

    effective_timestamp = datetime.now(timezone.utc).replace(tzinfo=None)

    close_current_records(
        engine=engine,
        changed_customers_df=changed_customers_df,
        effective_timestamp=effective_timestamp
    )

    records_to_insert_df = pd.concat(
        [
            new_customers_df,
            changed_customers_df,
        ],
        ignore_index=True
    )

    insert_scd2_records(
        engine=engine,
        customers_df=records_to_insert_df,
        effective_timestamp=effective_timestamp
    )

    logging.info("SCD Type 2 customer dimension processing completed successfully.")


if __name__ == "__main__":
    run_scd2_customer_load()