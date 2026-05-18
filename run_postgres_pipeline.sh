#!/bin/bash

set -e

echo "Starting full PostgreSQL retail data warehouse pipeline..."

echo "Step 1: Source schema validation"
python3 src/schema_validation.py

echo "Step 2: Bronze CSV load"
python3 src/bronze_load.py

echo "Step 3: Bronze API ingestion"
python3 src/api_ingestion.py

echo "Step 4: Silver validation"
python3 src/silver_validation.py

echo "Step 5: Gold transformation"
python3 src/gold_transform.py

echo "Step 6: SCD Type 2 customer dimension"
python3 src/scd2_customers.py

echo "Step 7: Indexes and statistics"
python3 src/postgres_indexes.py

echo "Step 8: SQL views"
python3 src/postgres_sql_views.py

echo "Step 9: Stored procedures and reconciliation audit"
python3 src/postgres_procedures.py

echo "Step 10: Data quality checks"
python3 src/postgres_data_quality.py

echo "Step 11: Analytics CSV exports"
python3 src/postgres_analytics.py

echo "Full PostgreSQL retail data warehouse pipeline completed successfully."