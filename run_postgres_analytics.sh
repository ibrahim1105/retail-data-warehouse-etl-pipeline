#!/bin/bash

echo "Exporting PostgreSQL analytics outputs..."

python3 src/postgres_analytics.py

echo "PostgreSQL analytics export completed."