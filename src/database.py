import logging
import sqlite3
from urllib.parse import quote_plus
from sqlalchemy import create_engine, text
from config import DATABASE_PATH, DB_TYPE, POSTGRES_CONFIG

def get_postgres_url():
    """
    Build the PostgreSQL connection URL for SQLAlchemy.
    Special characters in username/password are safely encoded.
    """

    user = quote_plus(POSTGRES_CONFIG["user"])
    password = quote_plus(POSTGRES_CONFIG["password"])
    host = POSTGRES_CONFIG["host"]
    port = POSTGRES_CONFIG["port"]
    database = POSTGRES_CONFIG["database"]

    postgres_url = (
        f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{database}"
    )

    return postgres_url


def create_sqlite_connection():
    """
    Create a SQLite database connection.
    This keeps backward compatibility with the existing project.
    """

    logging.info("Creating SQLite database connection.")

    conn = sqlite3.connect(DATABASE_PATH)

    logging.info(f"SQLite connection created: {DATABASE_PATH}")

    return conn


def create_postgres_engine():
    """
    Create a PostgreSQL SQLAlchemy engine.
    """

    logging.info("Creating PostgreSQL database engine.")

    postgres_url = get_postgres_url()

    engine = create_engine(postgres_url)

    logging.info(
        f"PostgreSQL engine created for database: {POSTGRES_CONFIG['database']}"
    )

    return engine


def get_database_connection():
    """
    Return the correct database connection based on DB_TYPE.

    If DB_TYPE is sqlite:
        returns sqlite3 connection

    If DB_TYPE is postgres:
        returns SQLAlchemy engine
    """

    if DB_TYPE == "sqlite":
        return create_sqlite_connection()

    if DB_TYPE == "postgres":
        return create_postgres_engine()

    raise ValueError(f"Unsupported DB_TYPE: {DB_TYPE}")


def test_postgres_connection():
    """
    Test PostgreSQL connection by running simple diagnostic queries.
    """

    engine = create_postgres_engine()

    with engine.connect() as connection:
        database_name = connection.execute(
            text("SELECT current_database();")
        ).scalar()

        current_user = connection.execute(
            text("SELECT current_user;")
        ).scalar()

        server_address = connection.execute(
            text("SELECT inet_server_addr();")
        ).scalar()

        server_port = connection.execute(
            text("SELECT inet_server_port();")
        ).scalar()

    print(f"Successfully connected to PostgreSQL database: {database_name}")
    print(f"Connected user: {current_user}")
    print(f"Server address: {server_address}")
    print(f"Server port: {server_port}")

if __name__ == "__main__":
    test_postgres_connection()