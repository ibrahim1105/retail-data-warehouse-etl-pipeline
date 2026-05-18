#!/bin/bash

# Environment variables for connecting the local Python pipeline
# to PostgreSQL running inside Docker.

export POSTGRES_HOST=localhost
export POSTGRES_PORT=5433
export POSTGRES_DB=retail_dw
export POSTGRES_USER=postgres
export POSTGRES_PASSWORD=postgres

echo "Docker PostgreSQL environment variables loaded."
echo "POSTGRES_HOST=$POSTGRES_HOST"
echo "POSTGRES_PORT=$POSTGRES_PORT"
echo "POSTGRES_DB=$POSTGRES_DB"
echo "POSTGRES_USER=$POSTGRES_USER"