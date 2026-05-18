#!/bin/bash

echo "Connecting to Docker PostgreSQL..."

psql -h localhost -p 5433 -U postgres -d retail_dw