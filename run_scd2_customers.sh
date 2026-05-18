#!/bin/bash

set -e

echo "Running SCD Type 2 customer dimension load..."

python3 src/scd2_customers.py

echo "SCD Type 2 customer dimension load completed successfully."