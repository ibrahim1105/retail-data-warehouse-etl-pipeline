#!/bin/bash

set -e

echo "Starting Docker PostgreSQL..."

docker compose up -d postgres

echo "Loading Docker PostgreSQL environment variables..."

export POSTGRES_HOST=localhost
export POSTGRES_PORT=5433
export POSTGRES_DB=retail_dw
export POSTGRES_USER=postgres
export POSTGRES_PASSWORD=postgres

echo "Running PostgreSQL pipeline against Docker database..."

./run_postgres_pipeline.sh

echo "Pipeline completed successfully using Docker PostgreSQL."