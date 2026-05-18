#!/bin/bash

set -e

echo "Running source schema validation..."

python3 src/schema_validation.py

echo "Source schema validation completed successfully."