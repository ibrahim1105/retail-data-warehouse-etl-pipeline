from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator


PROJECT_DIR = "/opt/airflow/project"


default_args = {
    "owner": "ibrahim",
    "depends_on_past": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=2),
}


with DAG(
    dag_id="retail_dw_postgres_pipeline",
    description="Orchestrates the PostgreSQL retail data warehouse pipeline",
    default_args=default_args,
    start_date=datetime(2026, 1, 1),
    schedule_interval=None,
    catchup=False,
    tags=["retail", "postgresql", "data-warehouse", "medallion"],
) as dag:

    source_schema_validation = BashOperator(
        task_id="source_schema_validation",
        bash_command=f"cd {PROJECT_DIR} && python src/schema_validation.py",
    )

    bronze_csv_load = BashOperator(
        task_id="bronze_csv_load",
        bash_command=f"cd {PROJECT_DIR} && python src/bronze_load.py",
    )

    bronze_api_ingestion = BashOperator(
        task_id="bronze_api_ingestion",
        bash_command=f"cd {PROJECT_DIR} && python src/api_ingestion.py",
    )

    silver_validation = BashOperator(
        task_id="silver_validation",
        bash_command=f"cd {PROJECT_DIR} && python src/silver_validation.py",
    )

    gold_transformation = BashOperator(
        task_id="gold_transformation",
        bash_command=f"cd {PROJECT_DIR} && python src/gold_transform.py",
    )

    scd2_customer_dimension = BashOperator(
        task_id="scd2_customer_dimension",
        bash_command=f"cd {PROJECT_DIR} && python src/scd2_customers.py",
    )

    indexes_and_statistics = BashOperator(
        task_id="indexes_and_statistics",
        bash_command=f"cd {PROJECT_DIR} && python src/postgres_indexes.py",
    )

    sql_views = BashOperator(
        task_id="sql_views",
        bash_command=f"cd {PROJECT_DIR} && python src/postgres_sql_views.py",
    )

    stored_procedures_audit = BashOperator(
        task_id="stored_procedures_audit",
        bash_command=f"cd {PROJECT_DIR} && python src/postgres_procedures.py",
    )

    data_quality_checks = BashOperator(
        task_id="data_quality_checks",
        bash_command=f"cd {PROJECT_DIR} && python src/postgres_data_quality.py",
    )

    analytics_exports = BashOperator(
        task_id="analytics_exports",
        bash_command=f"cd {PROJECT_DIR} && python src/postgres_analytics.py",
    )

    (
        source_schema_validation
        >> bronze_csv_load
        >> bronze_api_ingestion
        >> silver_validation
        >> gold_transformation
        >> scd2_customer_dimension
        >> indexes_and_statistics
        >> sql_views
        >> stored_procedures_audit
        >> data_quality_checks
        >> analytics_exports
    )