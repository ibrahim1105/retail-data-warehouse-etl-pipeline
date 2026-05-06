#!/bin/bash

echo "Creating PostgreSQL analytics and reconciliation views..."

python3 src/postgres_sql_views.py

echo "PostgreSQL views creation completed."