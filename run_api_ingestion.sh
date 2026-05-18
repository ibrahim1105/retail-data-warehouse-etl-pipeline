#!/bin/bash

set -e

echo "Running API ingestion into PostgreSQL Bronze layer..."

python3 src/api_ingestion.py

echo "API ingestion completed successfully."