import logging
from datetime import datetime, timezone

import pandas as pd
import requests
from sqlalchemy import text

from config import (
    BRONZE_SCHEMA,
    EXCHANGE_RATE_API_URL,
    BASE_CURRENCY,
    TARGET_CURRENCIES,
)
from database import create_postgres_engine


def setup_logging():
    """
    Configure logging for API ingestion.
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


def fetch_exchange_rates():
    """
    Fetch exchange rates from the public exchange rate API.

    Uses a no-key open API endpoint:
        https://open.er-api.com/v6/latest/{BASE_CURRENCY}

    Returns:
        API response as a dictionary.
    """

    logging.info("Fetching exchange rate data from API.")

    api_url = f"{EXCHANGE_RATE_API_URL}/{BASE_CURRENCY}"

    response = requests.get(
        api_url,
        timeout=30
    )

    response.raise_for_status()

    data = response.json()

    if data.get("result") != "success":
        raise ValueError(f"Exchange rate API returned unsuccessful response: {data}")

    logging.info("Exchange rate API response received successfully.")

    return data


def transform_exchange_rate_response(api_response):
    """
    Convert exchange rate API response into a tabular DataFrame.

    Output columns:
        base_currency
        target_currency
        exchange_rate
        rate_date
        ingested_at
        source_system
    """

    logging.info("Transforming exchange rate API response.")

    rates = api_response.get("rates", {})
    base_currency = api_response.get("base_code", BASE_CURRENCY)
    rate_timestamp = api_response.get("time_last_update_utc")

    if not rates:
        raise ValueError(f"API response does not contain exchange rates: {api_response}")

    records = []

    ingested_at = datetime.now(timezone.utc)

    for target_currency in TARGET_CURRENCIES:
        exchange_rate = rates.get(target_currency)

        if exchange_rate is None:
            logging.warning(f"Target currency missing from API response: {target_currency}")
            continue

        records.append(
            {
                "base_currency": base_currency,
                "target_currency": target_currency,
                "exchange_rate": exchange_rate,
                "rate_date": rate_timestamp,
                "ingested_at": ingested_at,
                "source_system": "exchange_rate_api_open",
            }
        )

    exchange_rates_df = pd.DataFrame(records)

    if exchange_rates_df.empty:
        raise ValueError("No target exchange rates were available after transformation.")

    exchange_rates_df["exchange_rate"] = pd.to_numeric(
        exchange_rates_df["exchange_rate"],
        errors="coerce"
    )

    exchange_rates_df["rate_date"] = pd.to_datetime(
        exchange_rates_df["rate_date"],
        errors="coerce"
    ).dt.date

    return exchange_rates_df


def load_exchange_rates_to_bronze(exchange_rates_df, engine):
    """
    Load exchange rate data into PostgreSQL Bronze schema.

    Avoid loading duplicate rows for the same base currency,
    target currency, rate date, and source system.
    """

    table_name = "stg_exchange_rates"

    existing_query = f"""
        SELECT base_currency, target_currency, rate_date, source_system
        FROM {BRONZE_SCHEMA}.{table_name};
    """

    try:
        existing_df = pd.read_sql_query(existing_query, engine)
    except Exception:
        existing_df = pd.DataFrame(
            columns=[
                "base_currency",
                "target_currency",
                "rate_date",
                "source_system",
            ]
        )

    merge_columns = [
        "base_currency",
        "target_currency",
        "rate_date",
        "source_system",
    ]

    exchange_rates_df["dedupe_key"] = (
        exchange_rates_df["base_currency"].astype(str)
        + "|"
        + exchange_rates_df["target_currency"].astype(str)
        + "|"
        + exchange_rates_df["rate_date"].astype(str)
        + "|"
        + exchange_rates_df["source_system"].astype(str)
    )

    existing_df["dedupe_key"] = (
        existing_df["base_currency"].astype(str)
        + "|"
        + existing_df["target_currency"].astype(str)
        + "|"
        + existing_df["rate_date"].astype(str)
        + "|"
        + existing_df["source_system"].astype(str)
    )

    existing_keys = set(existing_df["dedupe_key"])

    new_rows_df = exchange_rates_df[
        ~exchange_rates_df["dedupe_key"].isin(existing_keys)
    ].copy()

    new_rows_df = new_rows_df.drop(columns=["dedupe_key"])

    if new_rows_df.empty:
        logging.info("No new exchange rate rows found for API ingestion.")
        return 0

    new_rows_df.to_sql(
        table_name,
        engine,
        schema=BRONZE_SCHEMA,
        if_exists="append",
        index=False
    )

    logging.info(
        f"Loaded {len(new_rows_df):,} exchange rate rows into "
        f"{BRONZE_SCHEMA}.{table_name}"
    )

    return len(new_rows_df)


def run_api_ingestion():
    """
    Run API ingestion process.

    Steps:
        1. Connect to PostgreSQL
        2. Fetch exchange rates from API
        3. Transform response into tabular format
        4. Load data into Bronze schema
    """

    setup_logging()

    logging.info("Starting API ingestion process.")

    engine = create_postgres_engine()

    ensure_schema_exists(engine, BRONZE_SCHEMA)

    api_response = fetch_exchange_rates()

    exchange_rates_df = transform_exchange_rate_response(api_response)

    load_exchange_rates_to_bronze(exchange_rates_df, engine)

    logging.info("API ingestion process completed successfully.")


if __name__ == "__main__":
    run_api_ingestion()