from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"


def test_processed_output_files_exist():
    """
    Check that analytics CSV outputs exist after pipeline execution.
    """

    required_files = [
        "total_revenue.csv",
        "average_order_value.csv",
        "revenue_by_product.csv",
        "revenue_by_category.csv",
        "revenue_by_store.csv",
        "top_customers.csv",
        "monthly_revenue.csv",
        "revenue_by_payment_method.csv",
        "gold_summary.csv",
        "reconciliation_summary.csv",
        "data_quality_summary.csv",
    ]

    for file_name in required_files:
        file_path = PROCESSED_DATA_DIR / file_name
        assert file_path.exists(), f"Missing processed output file: {file_name}"


def test_processed_output_files_are_not_empty():
    """
    Check that analytics CSV outputs are not empty.
    """

    required_files = [
        "total_revenue.csv",
        "average_order_value.csv",
        "revenue_by_product.csv",
        "revenue_by_category.csv",
        "revenue_by_store.csv",
        "top_customers.csv",
        "monthly_revenue.csv",
        "revenue_by_payment_method.csv",
        "gold_summary.csv",
        "reconciliation_summary.csv",
        "data_quality_summary.csv",
    ]

    for file_name in required_files:
        file_path = PROCESSED_DATA_DIR / file_name
        df = pd.read_csv(file_path)
        assert len(df) > 0, f"Processed output file is empty: {file_name}"