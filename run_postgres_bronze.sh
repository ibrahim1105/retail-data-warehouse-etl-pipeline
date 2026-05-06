#!/bin/bash

echo "Running PostgreSQL Bronze load..."

python3 src/bronze_load.py

echo "PostgreSQL Bronze load completed."