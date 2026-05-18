#!/bin/bash

set -e

echo "Running test suite inside Docker pipeline container..."

docker compose run --rm pipeline pytest -v

echo "All Docker tests completed."