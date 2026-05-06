#!/bin/bash

set -e

echo "Running PostgreSQL pipeline and launching dashboard..."

./run_postgres_pipeline.sh

./run_dashboard.sh