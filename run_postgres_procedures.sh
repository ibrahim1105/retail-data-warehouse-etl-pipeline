#!/bin/bash

set -e

echo "Running PostgreSQL stored procedures and reconciliation audit..."

python3 src/postgres_procedures.py

echo "PostgreSQL stored procedure step completed successfully."