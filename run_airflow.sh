#!/bin/bash

set -e

echo "Starting PostgreSQL container..."

docker compose up -d postgres

echo "Creating Airflow metadata database if needed..."

docker exec retail_dw_postgres psql -U postgres -d postgres -tc "SELECT 1 FROM pg_database WHERE datname = 'airflow_metadata';" | grep -q 1 || docker exec retail_dw_postgres psql -U postgres -d postgres -c "CREATE DATABASE airflow_metadata;"

echo "Building Airflow image..."

docker compose build airflow-init airflow-webserver airflow-scheduler

echo "Initialising Airflow..."

docker compose up airflow-init

echo "Starting Airflow webserver and scheduler..."

docker compose up -d airflow-webserver airflow-scheduler

echo "Airflow is running at http://localhost:8080"
echo "Username: admin"
echo "Password: admin"