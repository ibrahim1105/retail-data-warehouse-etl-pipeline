#!/bin/bash

set -e

echo "Starting PostgreSQL container..."

docker compose up -d postgres

echo "Running Dockerised pipeline..."

docker compose run --rm pipeline

echo "Running Dockerised tests..."

docker compose run --rm pipeline pytest -v

echo "Pipeline and tests completed successfully."