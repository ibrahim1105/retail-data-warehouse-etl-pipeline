#!/bin/bash

echo "Starting Docker PostgreSQL container..."

docker compose up -d postgres

echo "Docker PostgreSQL is running on localhost:5433"