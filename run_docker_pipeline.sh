#!/bin/bash

set -e

echo "Building Docker pipeline image..."

docker compose build pipeline

echo "Running Dockerised PostgreSQL pipeline..."

docker compose run --rm pipeline

echo "Dockerised pipeline completed successfully."