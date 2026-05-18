import sys
from pathlib import Path

from sqlalchemy import text


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"

sys.path.insert(0, str(SRC_DIR))

from database import create_postgres_engine  # noqa: E402


def test_postgres_connection_works():
    """
    Check that Python can connect to PostgreSQL.
    """

    engine = create_postgres_engine()

    with engine.connect() as connection:
        database_name = connection.execute(
            text("SELECT current_database();")
        ).scalar()

    assert database_name == "retail_dw"