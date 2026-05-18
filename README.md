# Retail Data Warehouse Project  
## PostgreSQL Medallion Architecture with Docker, Airflow, Data Quality, SCD Type 2, and Streamlit

## Project Status

The project started as a simple SQLite ETL project and evolved into a production-style **PostgreSQL data warehouse pipeline** using Python, SQL, PostgreSQL, SQLAlchemy, pandas, Docker, Apache Airflow, Streamlit, shell scripting, data quality checks, source schema validation, reconciliation audit tables, stored procedures, SCD Type 2 dimensional modelling, and performance optimisation using indexes.

Advanced concepts such as Spark, Databricks, cloud deployment, dbt, streaming, lakehouse formats, advanced alerting, and enterprise dashboarding are intentionally left for a future project on a larger dataset.

---

# 1. Project Overview

This project simulates an end-to-end retail data engineering pipeline.

It ingests raw retail data, validates it, transforms it into a dimensional warehouse model, creates analytics views, performs data quality checks, exports dashboard-ready datasets, and visualises insights in a Streamlit dashboard.

The final architecture follows a **Medallion Architecture** pattern:

```text
Raw CSV Files + API Source
        ↓
Source Schema Validation
        ↓
PostgreSQL Bronze Layer
        ↓
PostgreSQL Silver Layer
        ↓
PostgreSQL Gold Layer
        ↓
SCD Type 2 Customer Dimension
        ↓
Indexes and Statistics
        ↓
SQL Analytics Views
        ↓
Stored Procedures and Reconciliation Audit
        ↓
Data Quality Checks
        ↓
CSV Analytics Exports
        ↓
Streamlit Dashboard
        ↓
Apache Airflow Orchestration
```

---

# 2. Business Problem

A retail company receives data from multiple operational sources:

- Customers
- Products
- Stores
- Orders
- Order items
- External exchange-rate API

The raw data may contain issues such as missing dates, invalid foreign keys, invalid quantities, duplicate transaction IDs, invalid emails, future-dated transactions, and schema drift.

The objective is to build a data pipeline that can validate incoming sources, load raw data, separate valid and rejected records, build analytics-ready models, track customer history, run data quality checks, export reporting outputs, and orchestrate the complete workflow.

---

# 3. Technology Stack

| Area | Tools Used |
|---|---|
| Programming | Python, SQL |
| Data Processing | pandas, PostgreSQL SQL |
| Database/Warehouse | PostgreSQL |
| Orchestration | Apache Airflow |
| Containerisation | Docker, Docker Compose |
| Dashboard | Streamlit |
| Data Quality | Custom validation, contracts, reconciliation |
| API Ingestion | requests |
| Database Access | SQLAlchemy, psycopg2 |
| Version Control | Git, GitHub |
| Scripting | Bash |

---

# 4. Final Project Structure

```text
retail_data_warehouse_project/
│
├── airflow/
│   ├── dags/
│   │   └── retail_dw_airflow_dag.py
│   ├── logs/
│   └── plugins/
│
├── data/
│   ├── raw/
│   │   ├── customers.csv
│   │   ├── products.csv
│   │   ├── stores.csv
│   │   ├── orders.csv
│   │   └── order_items.csv
│   ├── raw_backup_small/
│   └── processed/
│
├── docs/
│   └── performance_optimisation.md
│
├── legacy_sqlite/
│   ├── main.py
│   ├── validate.py
│   ├── transform.py
│   ├── analytics.py
│   ├── data_quality.py
│   ├── sql_views.py
│   ├── create_views.sql
│   └── run_pipeline.sh
│
├── sql/
│   ├── postgres_create_views.sql
│   ├── postgres_stored_procedures.sql
│   └── postgres_indexes.sql
│
├── src/
│   ├── config.py
│   ├── database.py
│   ├── data_contracts.py
│   ├── schema_validation.py
│   ├── generate_sample_data.py
│   ├── bronze_load.py
│   ├── api_ingestion.py
│   ├── silver_validation.py
│   ├── gold_transform.py
│   ├── scd2_customers.py
│   ├── postgres_indexes.py
│   ├── postgres_sql_views.py
│   ├── postgres_procedures.py
│   ├── postgres_data_quality.py
│   ├── postgres_analytics.py
│   └── dashboard.py
│
├── tests/
│   ├── test_project_structure.py
│   ├── test_raw_data_files.py
│   ├── test_database_connection.py
│   ├── test_postgres_objects.py
│   ├── test_processed_outputs.py
│   └── test_reconciliation.py
│
├── Dockerfile
├── Dockerfile.airflow
├── docker-compose.yml
├── .dockerignore
├── .gitignore
├── .env.example
├── requirements.txt
├── README.md
│
├── run_postgres_pipeline.sh
├── run_dashboard.sh
├── run_project.sh
├── run_docker_pipeline.sh
├── run_docker_dashboard.sh
├── run_docker_project.sh
├── run_docker_stack.sh
├── reset_docker_postgres.sh
│
├── run_schema_validation.sh
├── run_api_ingestion.sh
├── run_scd2_customers.sh
├── run_postgres_indexes.sh
├── run_postgres_procedures.sh
│
├── run_airflow.sh
├── trigger_airflow_pipeline.sh
└── stop_airflow.sh
```

---

# 5. Data Sources

## 5.1 Raw CSV Sources

| File | Description |
|---|---|
| `customers.csv` | Customer master data |
| `products.csv` | Product master data |
| `stores.csv` | Store master data |
| `orders.csv` | Order-level transactional data |
| `order_items.csv` | Product-level order line data |

## 5.2 API Source

The project includes API ingestion for exchange-rate data. API data is loaded into:

```text
bronze.stg_exchange_rates
```

This demonstrates support for both CSV ingestion and API ingestion.

---

# 6. Source Schema Validation

Before loading data into Bronze, the pipeline validates raw input files using source data contracts.

Files:

```text
src/data_contracts.py
src/schema_validation.py
run_schema_validation.sh
```

Validation checks include:

- Required files exist
- Files are readable
- Files are not empty
- Required columns exist
- Primary key columns exist
- Critical columns are populated
- Numeric columns are parseable
- Date columns are parseable
- Unexpected columns are reported

Output:

```text
data/processed/source_schema_validation_summary.csv
```

Hard failures stop the pipeline. Warnings are allowed to continue because row-level issues are handled later in the Silver validation layer.

---

# 7. Bronze Layer

The Bronze layer stores raw ingested data in PostgreSQL.

Schema:

```text
bronze
```

Tables:

```text
bronze.stg_customers
bronze.stg_products
bronze.stg_stores
bronze.stg_orders
bronze.stg_order_items
bronze.stg_exchange_rates
```

Master/reference tables use full refresh:

```text
customers
products
stores
```

Transaction tables use incremental loading:

| Table | Key |
|---|---|
| `bronze.stg_orders` | `order_id` |
| `bronze.stg_order_items` | `order_item_id` |

API exchange-rate data is loaded incrementally using this deduplication key:

```text
base_currency + target_currency + rate_date + source_system
```

---

# 8. Silver Layer

The Silver layer validates Bronze transaction data and separates valid and rejected rows.

Schema:

```text
silver
```

Tables:

```text
silver.valid_orders
silver.valid_order_items
silver.rejected_orders
silver.rejected_order_items
```

## Silver Validation Rules

### Orders

- `order_date` must not be missing
- `customer_id` must exist in customer master
- `store_id` must exist in store master
- Duplicate `order_id` records are rejected except the first occurrence

### Order Items

- `order_id` must exist in valid Silver orders
- `product_id` must exist in product master
- `quantity` must be numeric
- `quantity` must be greater than zero
- Duplicate `order_item_id` records are rejected except the first occurrence

Rejected rows include a `rejection_reason` column for auditability.

---

# 9. Gold Layer

The Gold layer contains analytics-ready dimension and fact tables.

Schema:

```text
gold
```

Tables:

```text
gold.dim_customers
gold.dim_products
gold.dim_stores
gold.dim_dates
gold.fact_sales
gold.dim_customers_scd2
```

## Star Schema

```text
                 gold.dim_customers
                        |
gold.dim_products — gold.fact_sales — gold.dim_stores
                        |
                  gold.dim_dates
```

## Fact Table

`gold.fact_sales` contains:

```text
order_id
order_item_id
customer_id
product_id
store_id
order_date
payment_method
quantity
unit_price
total_amount
```

`total_amount` is calculated as:

```text
quantity × unit_price
```

---

# 10. SCD Type 2 Customer Dimension

The project includes an SCD Type 2 customer dimension:

```text
gold.dim_customers_scd2
```

This preserves customer history when customer attributes change.

Columns include:

```text
customer_sk
customer_id
customer_name
email
city
country
signup_date
effective_from
effective_to
is_current
record_hash
created_at
updated_at
```

## SCD Type 2 Logic

The pipeline:

1. Reads current Bronze customer snapshot
2. Cleans and deduplicates customers
3. Creates a `record_hash` from tracked attributes
4. Compares incoming records with current SCD2 records
5. Inserts new customers
6. Closes old versions for changed customers
7. Inserts new current versions

This demonstrates surrogate keys, natural keys, effective dating, current/historical flags, hash-based change detection, and historical dimension modelling.

---

# 11. Analytics SQL Views

Analytics views are created in the PostgreSQL `analytics` schema.

Views:

```text
analytics.vw_revenue_by_product
analytics.vw_revenue_by_category
analytics.vw_revenue_by_store
analytics.vw_top_customers
analytics.vw_monthly_revenue
analytics.vw_payment_method_revenue
analytics.vw_total_revenue
analytics.vw_average_order_value
analytics.vw_gold_summary
analytics.vw_reconciliation_summary
```

These views provide a semantic/reporting layer over the Gold tables.

---

# 12. Data Quality Layer

The project includes data quality checks across Bronze, Silver, and Gold layers.

Schema:

```text
dq
```

Tables/views:

```text
dq.data_quality_summary
dq.pipeline_reconciliation_audit
dq.vw_latest_reconciliation_audit
dq.vw_reconciliation_audit_summary
```

## Data Quality Dimensions

Checks include:

- Completeness
- Validity
- Uniqueness
- Consistency
- Accuracy
- Timeliness
- Reconciliation

Output:

```text
dq.data_quality_summary
data/processed/data_quality_summary.csv
```

---

# 13. Reconciliation Checks

The project verifies that rows are not silently lost between layers.

Checks:

```text
Bronze orders = Silver valid orders + Silver rejected orders

Bronze order items = Silver valid order items + Silver rejected order items

Silver valid order items = Gold fact_sales rows
```

The current reconciliation result is available in:

```text
analytics.vw_reconciliation_summary
```

Historical reconciliation is stored in:

```text
dq.pipeline_reconciliation_audit
```

Exports:

```text
data/processed/reconciliation_summary.csv
data/processed/latest_reconciliation_audit.csv
data/processed/reconciliation_audit_summary.csv
data/processed/reconciliation_audit_history.csv
```

---

# 14. Stored Procedures

The project includes PostgreSQL stored procedures.

SQL file:

```text
sql/postgres_stored_procedures.sql
```

Python runner:

```text
src/postgres_procedures.py
```

Main procedure:

```sql
CALL dq.refresh_pipeline_reconciliation_audit();
```

This procedure reads the reconciliation view and inserts audit rows into:

```text
dq.pipeline_reconciliation_audit
```

This demonstrates database-side logic and production-style audit tracking.

---

# 15. Indexes and Performance Optimisation

The project includes PostgreSQL indexes for:

- Join keys
- Filter columns
- Analytics queries
- SCD2 lookups
- Reconciliation audit queries
- Data quality summaries

Files:

```text
sql/postgres_indexes.sql
src/postgres_indexes.py
run_postgres_indexes.sh
docs/performance_optimisation.md
```

The pipeline also runs:

```sql
ANALYZE
```

to update PostgreSQL statistics after index creation.

Performance can be reviewed using:

```sql
EXPLAIN ANALYZE
```

---

# 16. Analytics CSV Exports

The pipeline exports dashboard-ready CSV files into:

```text
data/processed/
```

Main outputs:

| File | Description |
|---|---|
| `total_revenue.csv` | Overall revenue |
| `average_order_value.csv` | Average order value |
| `revenue_by_product.csv` | Product-level revenue |
| `revenue_by_category.csv` | Category-level revenue |
| `revenue_by_store.csv` | Store-level revenue |
| `top_customers.csv` | Customer spending |
| `monthly_revenue.csv` | Monthly revenue trend |
| `revenue_by_payment_method.csv` | Payment method revenue |
| `gold_summary.csv` | Gold layer summary |
| `reconciliation_summary.csv` | Layer reconciliation |
| `data_quality_summary.csv` | Data quality results |
| `source_schema_validation_summary.csv` | Source contract validation |
| `latest_reconciliation_audit.csv` | Latest audit run |
| `reconciliation_audit_summary.csv` | Grouped audit summary |
| `reconciliation_audit_history.csv` | Full audit history |
| `dim_customers_scd2.csv` | SCD2 customer dimension |

---

# 17. Streamlit Dashboard

The dashboard is built with Streamlit.

File:

```text
src/dashboard.py
```

It shows:

- Total revenue
- Average order value
- Total orders
- Total quantity sold
- Executive summary
- Top N products by revenue
- Revenue by category
- Top N stores by revenue
- Revenue by payment method
- Monthly revenue trend
- Top customers
- Source schema validation
- Data quality summary
- Reconciliation summary
- Pipeline audit and reconciliation history

The dashboard is designed for larger datasets using Top N controls, expandable full tables, KPI cards, engineering health indicators, and reconciliation audit visibility.

Run locally:

```bash
./run_dashboard.sh
```

Run with Docker:

```bash
docker compose up -d dashboard
```

Open:

```text
http://localhost:8501
```

---

# 18. Dockerisation

The project is Dockerised using Docker Compose.

Services:

```text
postgres
pipeline
dashboard
airflow-init
airflow-webserver
airflow-scheduler
```

## PostgreSQL Container

Runs PostgreSQL 17.

Local access:

```text
localhost:5433
```

Inside Docker Compose:

```text
postgres:5432
```

## Pipeline Container

Runs the full Python pipeline inside Docker.

Command:

```bash
docker compose run --rm pipeline
```

## Dashboard Container

Runs Streamlit inside Docker.

Command:

```bash
docker compose up -d dashboard
```

## Airflow Containers

Run Airflow webserver and scheduler.

Command:

```bash
./run_airflow.sh
```

Open:

```text
http://localhost:8080
```

Login:

```text
username: admin
password: admin
```

---

# 19. Apache Airflow Orchestration

Airflow is used to orchestrate the full pipeline.

DAG file:

```text
airflow/dags/retail_dw_airflow_dag.py
```

DAG name:

```text
retail_dw_postgres_pipeline
```

Tasks:

```text
source_schema_validation
bronze_csv_load
bronze_api_ingestion
silver_validation
gold_transformation
scd2_customer_dimension
indexes_and_statistics
sql_views
stored_procedures_audit
data_quality_checks
analytics_exports
```

The DAG is manually triggered with:

```bash
./trigger_airflow_pipeline.sh
```

or through the Airflow UI.

Airflow provides task dependencies, task logs, retry behaviour, UI monitoring, manual DAG triggering, and production-style workflow orchestration.

---

# 20. Automated Tests

The project includes pytest-based tests.

Folder:

```text
tests/
```

Test files:

```text
test_project_structure.py
test_raw_data_files.py
test_database_connection.py
test_postgres_objects.py
test_processed_outputs.py
test_reconciliation.py
```

These tests validate project structure, raw input files, PostgreSQL connection, database objects, processed outputs, and reconciliation status.

Run locally:

```bash
./run_tests.sh
```

Run in Docker:

```bash
./run_docker_tests.sh
```

Run pipeline and tests together:

```bash
./run_docker_pipeline_and_tests.sh
```

---

# 21. Environment Variables

Database connection is controlled using environment variables.

Example:

```env
POSTGRES_HOST=localhost
POSTGRES_PORT=5433
POSTGRES_DB=retail_dw
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
```

For Docker PostgreSQL:

```bash
source docker_env.sh
```

Do not commit real passwords. Use `.env.example` as a template.

---

# 22. How to Run the Project

## Option 1: Local Python against Docker PostgreSQL

Start Docker PostgreSQL:

```bash
docker compose up -d postgres
```

Load environment variables:

```bash
source docker_env.sh
```

Run pipeline:

```bash
./run_postgres_pipeline.sh
```

Run dashboard:

```bash
./run_dashboard.sh
```

---

## Option 2: Dockerised Pipeline

Start PostgreSQL:

```bash
docker compose up -d postgres
```

Run pipeline:

```bash
docker compose run --rm pipeline
```

Run dashboard:

```bash
docker compose up -d dashboard
```

Open:

```text
http://localhost:8501
```

---

## Option 3: Full Docker Stack

Run:

```bash
./run_docker_stack.sh
```

Open dashboard:

```text
http://localhost:8501
```

---

## Option 4: Airflow Orchestration

Start Airflow:

```bash
./run_airflow.sh
```

Open Airflow:

```text
http://localhost:8080
```

Login:

```text
admin / admin
```

Trigger DAG:

```bash
./trigger_airflow_pipeline.sh
```

Or trigger manually in the Airflow UI.

---

# 23. Main Pipeline Order

The final pipeline order is:

```text
Step 1: Source schema validation
Step 2: Bronze CSV load
Step 3: Bronze API ingestion
Step 4: Silver validation
Step 5: Gold transformation
Step 6: SCD Type 2 customer dimension
Step 7: Indexes and statistics
Step 8: SQL views
Step 9: Stored procedures and reconciliation audit
Step 10: Data quality checks
Step 11: Analytics CSV exports
```

---

# 24. Project Milestones Completed

## Phase 1: Basic ETL Foundation

- Created a basic Python ETL project
- Loaded CSV data into SQLite
- Created simple transformations and aggregations
- Explained extract, transform, load concepts

## Phase 2: Retail Data Warehouse Foundation

- Created retail project structure
- Added raw CSV files
- Built staging load
- Added validation layer
- Added transformation layer
- Added analytics exports
- Added logging
- Added Streamlit dashboard

## Phase 3: Data Quality and Documentation

- Added data quality checks
- Added reconciliation logic
- Added README documentation
- Added `.gitignore`
- Added shell scripts
- Uploaded to GitHub

## Phase 4: PostgreSQL Migration

- Installed and connected to PostgreSQL
- Added SQLAlchemy connection
- Migrated Bronze layer
- Migrated Silver validation
- Migrated Gold transformation
- Added SQL analytics views
- Added data quality summary
- Added PostgreSQL analytics exports
- Improved dashboard for larger datasets
- Cleaned project structure

## Phase 5: Dockerisation

- Dockerised PostgreSQL
- Connected local Python to Docker PostgreSQL
- Dockerised Python pipeline
- Dockerised Streamlit dashboard
- Added Docker helper scripts

## Phase 6: Testing and API Ingestion

- Added automated pytest tests
- Added API ingestion for exchange rates
- Added incremental API deduplication

## Phase 7: Database Engineering

- Added stored procedures
- Added reconciliation audit table
- Added audit history exports
- Added audit results to dashboard
- Added SCD Type 2 customer dimension
- Added PostgreSQL indexes
- Added performance notes

## Phase 8: Data Contracts and Airflow

- Added source data contracts
- Added schema validation
- Added dashboard source validation section
- Added Airflow DAG orchestration
- Added Airflow Docker services
- Added Airflow helper scripts

---

# 25. Skills Demonstrated

## Programming

- Python scripting
- Modular code design
- SQL transformations
- Shell scripting

## Data Engineering

- ETL pipeline design
- Batch ingestion
- API ingestion
- Incremental loading
- Source schema validation
- Data contracts
- Data quality checks
- Rejected record handling
- Reconciliation checks
- Audit history tracking

## Warehousing

- PostgreSQL schemas
- Medallion Architecture
- Bronze/Silver/Gold layers
- Star schema modelling
- Fact and dimension tables
- SCD Type 2 customer dimension
- SQL views
- Stored procedures
- Indexes
- Query optimisation

## DevOps / Orchestration

- Docker
- Docker Compose
- Airflow DAGs
- Airflow scheduler and webserver
- Containerised PostgreSQL
- Containerised ETL pipeline
- Containerised dashboard

## Dashboarding

- Streamlit
- KPI cards
- Top N analysis
- Trend charts
- Data quality visibility
- Reconciliation audit visibility

## Testing

- pytest
- Project structure tests
- Raw data tests
- Database connection tests
- PostgreSQL object tests
- Processed output tests
- Reconciliation tests

---

# 26. What Was Intentionally Left for Future Projects

The following advanced topics were intentionally not added to this retail data warehouse project:

- Apache Spark
- PySpark
- Databricks
- dbt
- Snowflake
- BigQuery
- Redshift
- AWS/Azure/GCP deployment
- Kafka streaming in this project
- Delta Lake
- Apache Iceberg
- Apache Hudi
- Kubernetes
- Terraform
- Advanced dashboard alerts
- Production-grade notification system

These will be better explored in a future project using a larger dataset and a more advanced architecture.

A concise explanation of this project:

> I built a PostgreSQL-based retail data warehouse pipeline following Medallion Architecture. The pipeline validates raw source files using data contracts, loads CSV and API data into a Bronze layer, validates and separates clean and rejected records in Silver, transforms data into Gold fact and dimension tables, implements an SCD Type 2 customer dimension, creates analytics SQL views, runs data quality and reconciliation checks, stores reconciliation audit history using PostgreSQL stored procedures, exports dashboard-ready CSV outputs, and visualises business and pipeline health metrics in Streamlit. I also Dockerised PostgreSQL, the pipeline, the dashboard, and added Apache Airflow orchestration for task-level scheduling and monitoring.

---

# 28. Final Project Summary

This project demonstrates how raw operational retail data can be transformed into a reliable analytics warehouse.

It includes:

```text
Source validation
Bronze ingestion
Silver validation
Gold modelling
SCD Type 2
SQL views
Stored procedures
Indexes
Data quality
Reconciliation audits
CSV exports
Dashboard
Docker
Airflow
Automated tests
```

