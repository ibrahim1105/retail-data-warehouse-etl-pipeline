#!/bin/bash

echo "Running PostgreSQL data quality checks..."

python3 src/postgres_data_quality.py

echo "PostgreSQL data quality checks completed."