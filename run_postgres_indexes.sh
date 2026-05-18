#!/bin/bash

set -e

echo "Creating PostgreSQL indexes and updating statistics..."

python3 src/postgres_indexes.py

echo "PostgreSQL indexes and statistics completed successfully."