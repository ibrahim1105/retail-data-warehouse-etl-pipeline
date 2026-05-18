#!/bin/bash

set -e

echo "Triggering Airflow DAG: retail_dw_postgres_pipeline"

docker compose exec airflow-webserver airflow dags trigger retail_dw_postgres_pipeline

echo "DAG triggered successfully."