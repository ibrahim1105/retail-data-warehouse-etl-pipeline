#!/bin/bash

echo "Running PostgreSQL Gold transformation layer..."

python3 src/gold_transform.py

echo "PostgreSQL Gold transformation completed."