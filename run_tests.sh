#!/bin/bash

set -e

echo "Running local pytest test suite..."

pytest -v

echo "All local tests completed."