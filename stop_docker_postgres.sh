#!/bin/bash

echo "Stopping Docker PostgreSQL container..."

docker compose stop postgres

echo "Docker PostgreSQL stopped."