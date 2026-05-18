#!/bin/bash

echo "Stopping Airflow services..."

docker compose stop airflow-webserver airflow-scheduler

echo "Airflow services stopped."