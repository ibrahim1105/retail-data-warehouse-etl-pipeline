#!/bin/bash

echo "Stopping Docker services and removing PostgreSQL volume..."

docker compose down -v

echo "Docker PostgreSQL data volume removed."
echo "Run docker compose up -d postgres to start fresh."