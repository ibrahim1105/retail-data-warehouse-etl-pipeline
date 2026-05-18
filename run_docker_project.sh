#!/bin/bash

set -e

echo "Starting Docker PostgreSQL..."

docker compose up -d postgres

echo "Running Dockerised ETL pipeline..."

docker compose run --rm pipeline

echo "Starting Dockerised Streamlit dashboard..."

docker compose up dashboard