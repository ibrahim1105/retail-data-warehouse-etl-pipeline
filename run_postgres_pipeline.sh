#!/bin/bash

set -e

echo "Starting full PostgreSQL retail data warehouse pipeline..."

echo "Step 1: Bronze load"
python3 src/bronze_load.py

echo "Step 2: Silver validation"
python3 src/silver_validation.py

echo "Step 3: Gold transformation"
python3 src/gold_transform.py

echo "Step 4: SQL views"
python3 src/postgres_sql_views.py

echo "Step 5: Data quality checks"
python3 src/postgres_data_quality.py

echo "Step 6: Analytics CSV exports"
python3 src/postgres_analytics.py

echo "Full PostgreSQL retail data warehouse pipeline completed successfully."