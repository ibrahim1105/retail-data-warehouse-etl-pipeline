import sys
from pathlib import Path

import pandas as pd
from sqlalchemy import text


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"

sys.path.insert(0, str(SRC_DIR))

from database import create_postgres_engine  # noqa: E402


def test_database_reconciliation_status_is_pass():
    """
    Check that database reconciliation summary has PASS status for all checks.
    """

    engine = create_postgres_engine()

    query = """
        SELECT *
        FROM analytics.vw_reconciliation_summary;
    """

    with engine.connect() as connection:
        reconciliation_df = pd.read_sql_query(text(query), connection)

    assert len(reconciliation_df) > 0, "Reconciliation summary view returned no rows"

    failed_checks = reconciliation_df[
        reconciliation_df["reconciliation_status"] != "PASS"
    ]

    assert failed_checks.empty, (
        "Some database reconciliation checks failed: "
        f"{failed_checks.to_dict(orient='records')}"
    )


def test_csv_reconciliation_status_is_pass():
    """
    Check that exported reconciliation CSV has PASS status for all checks.
    """

    file_path = PROCESSED_DATA_DIR / "reconciliation_summary.csv"

    reconciliation_df = pd.read_csv(file_path)

    assert len(reconciliation_df) > 0, "Reconciliation CSV is empty"

    failed_checks = reconciliation_df[
        reconciliation_df["reconciliation_status"] != "PASS"
    ]

    assert failed_checks.empty, (
        "Some CSV reconciliation checks failed: "
        f"{failed_checks.to_dict(orient='records')}"
    )