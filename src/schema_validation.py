import logging
from pathlib import Path

import pandas as pd

from config import RAW_DATA_DIR, PROCESSED_DATA_DIR
from data_contracts import RAW_DATA_CONTRACTS


def setup_logging():
    """
    Configure logging for source schema validation.
    """

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s"
    )


def add_validation_result(results, file_name, check_name, status, details):
    """
    Add one validation result record.
    """

    results.append(
        {
            "file_name": file_name,
            "check_name": check_name,
            "status": status,
            "details": details,
        }
    )


def validate_file_exists(file_path, file_name, results):
    """
    Check whether the source file exists.
    """

    if file_path.exists():
        add_validation_result(
            results,
            file_name,
            "File exists",
            "PASS",
            f"{file_name} exists."
        )
        return True

    add_validation_result(
        results,
        file_name,
        "File exists",
        "FAIL",
        f"{file_name} is missing from {RAW_DATA_DIR}."
    )
    return False


def validate_file_not_empty(df, file_name, results):
    """
    Check whether the file has at least one row.
    """

    if len(df) > 0:
        add_validation_result(
            results,
            file_name,
            "File is not empty",
            "PASS",
            f"{file_name} contains {len(df):,} rows."
        )
        return True

    add_validation_result(
        results,
        file_name,
        "File is not empty",
        "FAIL",
        f"{file_name} has zero rows."
    )
    return False


def validate_required_columns(df, file_name, contract, results):
    """
    Check whether all required columns exist.
    """

    required_columns = contract["required_columns"]
    actual_columns = df.columns.tolist()

    missing_columns = [
        column for column in required_columns
        if column not in actual_columns
    ]

    unexpected_columns = [
        column for column in actual_columns
        if column not in required_columns
    ]

    if not missing_columns:
        add_validation_result(
            results,
            file_name,
            "Required columns exist",
            "PASS",
            "All required columns are present."
        )
        required_columns_passed = True
    else:
        add_validation_result(
            results,
            file_name,
            "Required columns exist",
            "FAIL",
            f"Missing required columns: {missing_columns}"
        )
        required_columns_passed = False

    if unexpected_columns:
        add_validation_result(
            results,
            file_name,
            "Unexpected columns check",
            "WARNING",
            f"Unexpected columns found: {unexpected_columns}"
        )
    else:
        add_validation_result(
            results,
            file_name,
            "Unexpected columns check",
            "PASS",
            "No unexpected columns found."
        )

    return required_columns_passed


def validate_primary_key_column(df, file_name, contract, results):
    """
    Check primary key presence and basic completeness.
    """

    primary_key = contract["primary_key"]

    if primary_key not in df.columns:
        add_validation_result(
            results,
            file_name,
            "Primary key column exists",
            "FAIL",
            f"Primary key column {primary_key} is missing."
        )
        return False

    add_validation_result(
        results,
        file_name,
        "Primary key column exists",
        "PASS",
        f"Primary key column {primary_key} exists."
    )

    null_count = df[primary_key].isna().sum()
    blank_count = (df[primary_key].astype(str).str.strip() == "").sum()
    missing_count = int(null_count + blank_count)

    if missing_count == 0:
        add_validation_result(
            results,
            file_name,
            "Primary key is populated",
            "PASS",
            f"Primary key {primary_key} has no missing values."
        )
    else:
        add_validation_result(
            results,
            file_name,
            "Primary key is populated",
            "FAIL",
            f"Primary key {primary_key} has {missing_count:,} missing values."
        )

    duplicate_count = df[primary_key].astype(str).duplicated().sum()

    if duplicate_count == 0:
        add_validation_result(
            results,
            file_name,
            "Primary key uniqueness",
            "PASS",
            f"Primary key {primary_key} has no duplicate values."
        )
    else:
        add_validation_result(
            results,
            file_name,
            "Primary key uniqueness",
            "WARNING",
            f"Primary key {primary_key} has {duplicate_count:,} duplicate rows. "
            "This may be intentional in dirty synthetic data and will be handled downstream."
        )

    return True


def validate_critical_columns(df, file_name, contract, results):
    """
    Check whether critical columns are not completely empty.
    """

    for column in contract["critical_columns"]:
        if column not in df.columns:
            add_validation_result(
                results,
                file_name,
                f"Critical column populated - {column}",
                "FAIL",
                f"Critical column {column} is missing."
            )
            continue

        non_null_count = df[column].notna().sum()
        non_blank_count = (df[column].astype(str).str.strip() != "").sum()

        if non_null_count > 0 and non_blank_count > 0:
            add_validation_result(
                results,
                file_name,
                f"Critical column populated - {column}",
                "PASS",
                f"Critical column {column} contains values."
            )
        else:
            add_validation_result(
                results,
                file_name,
                f"Critical column populated - {column}",
                "FAIL",
                f"Critical column {column} is completely empty."
            )


def validate_numeric_columns(df, file_name, contract, results):
    """
    Check whether numeric columns can be converted to numeric values.

    Dirty rows are reported as WARNING because Silver validation may reject them later.
    """

    for column in contract["numeric_columns"]:
        if column not in df.columns:
            add_validation_result(
                results,
                file_name,
                f"Numeric column exists - {column}",
                "FAIL",
                f"Numeric column {column} is missing."
            )
            continue

        numeric_values = pd.to_numeric(df[column], errors="coerce")

        invalid_count = numeric_values.isna().sum() - df[column].isna().sum()
        invalid_count = int(max(invalid_count, 0))

        if invalid_count == 0:
            add_validation_result(
                results,
                file_name,
                f"Numeric conversion - {column}",
                "PASS",
                f"Column {column} can be converted to numeric values."
            )
        else:
            add_validation_result(
                results,
                file_name,
                f"Numeric conversion - {column}",
                "WARNING",
                f"Column {column} has {invalid_count:,} non-numeric values. "
                "These rows may be rejected downstream."
            )


def validate_date_columns(df, file_name, contract, results):
    """
    Check whether date columns can be parsed as dates.

    Dirty rows are reported as WARNING because downstream validation handles row-level rejection.
    """

    for column in contract["date_columns"]:
        if column not in df.columns:
            add_validation_result(
                results,
                file_name,
                f"Date column exists - {column}",
                "FAIL",
                f"Date column {column} is missing."
            )
            continue

        parsed_dates = pd.to_datetime(df[column], errors="coerce")

        invalid_count = parsed_dates.isna().sum() - df[column].isna().sum()
        invalid_count = int(max(invalid_count, 0))

        if invalid_count == 0:
            add_validation_result(
                results,
                file_name,
                f"Date parsing - {column}",
                "PASS",
                f"Column {column} can be parsed as dates."
            )
        else:
            add_validation_result(
                results,
                file_name,
                f"Date parsing - {column}",
                "WARNING",
                f"Column {column} has {invalid_count:,} invalid date values. "
                "These rows may be rejected downstream."
            )


def validate_single_file(file_name, contract, results):
    """
    Validate one source file against its data contract.
    """

    file_path = RAW_DATA_DIR / file_name

    logging.info(f"Validating source file: {file_name}")

    file_exists = validate_file_exists(file_path, file_name, results)

    if not file_exists:
        return

    try:
        df = pd.read_csv(file_path)
    except Exception as error:
        add_validation_result(
            results,
            file_name,
            "File can be read",
            "FAIL",
            f"Could not read CSV file. Error: {error}"
        )
        return

    add_validation_result(
        results,
        file_name,
        "File can be read",
        "PASS",
        "CSV file read successfully."
    )

    file_not_empty = validate_file_not_empty(df, file_name, results)

    if not file_not_empty:
        return

    required_columns_passed = validate_required_columns(
        df,
        file_name,
        contract,
        results
    )

    if not required_columns_passed:
        return

    validate_primary_key_column(df, file_name, contract, results)
    validate_critical_columns(df, file_name, contract, results)
    validate_numeric_columns(df, file_name, contract, results)
    validate_date_columns(df, file_name, contract, results)


def write_validation_results(results):
    """
    Write schema validation results to data/processed.
    """

    validation_df = pd.DataFrame(results)

    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)

    output_path = PROCESSED_DATA_DIR / "source_schema_validation_summary.csv"

    validation_df.to_csv(output_path, index=False)

    logging.info(f"Source schema validation summary written to: {output_path}")

    return validation_df


def fail_pipeline_if_contract_failed(validation_df):
    """
    Stop the pipeline if any hard FAIL checks exist.
    """

    failed_checks = validation_df[validation_df["status"] == "FAIL"]

    if not failed_checks.empty:
        logging.error("Source schema validation failed.")

        for _, row in failed_checks.iterrows():
            logging.error(
                f"{row['file_name']} | {row['check_name']} | {row['details']}"
            )

        raise ValueError(
            "Source schema validation failed. "
            "Review data/processed/source_schema_validation_summary.csv"
        )

    warning_checks = validation_df[validation_df["status"] == "WARNING"]

    if not warning_checks.empty:
        logging.warning(
            f"Source schema validation completed with {len(warning_checks):,} warnings."
        )
    else:
        logging.info("Source schema validation completed without warnings.")


def run_schema_validation():
    """
    Run source schema validation for all raw CSV files.
    """

    setup_logging()

    logging.info("Starting source schema validation.")

    results = []

    for file_name, contract in RAW_DATA_CONTRACTS.items():
        validate_single_file(file_name, contract, results)

    validation_df = write_validation_results(results)

    total_checks = len(validation_df)
    pass_checks = len(validation_df[validation_df["status"] == "PASS"])
    warning_checks = len(validation_df[validation_df["status"] == "WARNING"])
    fail_checks = len(validation_df[validation_df["status"] == "FAIL"])

    logging.info("Source Schema Validation Summary:")
    logging.info(f"Total checks: {total_checks}")
    logging.info(f"PASS checks: {pass_checks}")
    logging.info(f"WARNING checks: {warning_checks}")
    logging.info(f"FAIL checks: {fail_checks}")

    fail_pipeline_if_contract_failed(validation_df)

    logging.info("Source schema validation completed successfully.")


if __name__ == "__main__":
    run_schema_validation()