#!/bin/bash

set -e

echo "Starting Docker PostgreSQL..."

docker compose up -d postgres

echo "Running Dockerised ETL pipeline..."

docker compose run --rm pipeline

echo "Starting Dockerised dashboard in background..."

docker compose up -d dashboard

echo "Docker stack is running."
echo "Open dashboard at: http://localhost:8501"