# Retail Data Warehouse Pipeline with PostgreSQL Medallion Architecture

## Project Overview

This project is an end-to-end retail data warehouse pipeline built using Python, pandas, PostgreSQL, SQLAlchemy, SQL, and Streamlit.

The pipeline follows a Medallion Architecture pattern:

```text
Raw CSV Files
    ↓
PostgreSQL Bronze Schema
    ↓
PostgreSQL Silver Schema
    ↓
PostgreSQL Gold Schema
    ↓
Analytics SQL Views
    ↓
Data Quality Summary
    ↓
CSV Reporting Outputs
    ↓
Streamlit Dashboard
```

The project started as a SQLite-based ETL project and was later migrated into a more production-style PostgreSQL architecture with Bronze, Silver, Gold, Analytics, and Data Quality schemas.

---

## Business Problem

A retail business receives operational sales data from multiple source files, including customers, products, stores, orders, and order items.

The raw data may contain quality issues such as:

- Missing order dates
- Invalid customer IDs
- Invalid store IDs
- Invalid product IDs
- Invalid or negative quantities
- Duplicate transaction IDs
- Invalid email formats
- Future-dated orders

The goal of this project is to build a reliable data pipeline that:

- Ingests raw retail data
- Loads source data into a Bronze layer
- Validates and separates valid/rejected records in Silver
- Transforms validated data into a Gold star schema
- Creates reusable SQL analytics views
- Runs data quality and reconciliation checks
- Exports dashboard-ready CSV outputs
- Displays business insights in an interactive Streamlit dashboard

---

## Tools and Technologies

- Python
- pandas
- PostgreSQL
- SQLAlchemy
- psycopg2
- SQL
- Streamlit
- Shell scripting
- VS Code
- Git and GitHub

---

## Architecture

### Bronze Layer

The Bronze layer stores raw ingested data from CSV files.

Example tables:

```text
bronze.stg_customers
bronze.stg_products
bronze.stg_stores
bronze.stg_orders
bronze.stg_order_items
```

Master/reference tables are fully refreshed:

```text
customers
products
stores
```

Transactional tables are loaded incrementally:

```text
orders
order_items
```

Incremental loading is based on primary keys:

| Table | Incremental Key |
|---|---|
| bronze.stg_orders | order_id |
| bronze.stg_order_items | order_item_id |

---

### Silver Layer

The Silver layer validates Bronze data and separates clean records from rejected records.

Example tables:

```text
silver.valid_orders
silver.valid_order_items
silver.rejected_orders
silver.rejected_order_items
```

Validation rules include:

| Dataset | Validation Rule |
|---|---|
| Orders | order_date must not be missing |
| Orders | customer_id must exist in customer master |
| Orders | store_id must exist in store master |
| Orders | duplicate order_id records are rejected except first occurrence |
| Order Items | order_id must exist in valid orders |
| Order Items | product_id must exist in product master |
| Order Items | quantity must be numeric |
| Order Items | quantity must be greater than zero |
| Order Items | duplicate order_item_id records are rejected except first occurrence |

Rejected records are stored with a `rejection_reason` column for auditability.

---

### Gold Layer

The Gold layer contains analytics-ready dimension and fact tables.

Example tables:

```text
gold.dim_customers
gold.dim_products
gold.dim_stores
gold.dim_dates
gold.fact_sales
```

The Gold layer follows a star schema:

```text
                 gold.dim_customers
                        |
gold.dim_products — gold.fact_sales — gold.dim_stores
                        |
                  gold.dim_dates
```

The main fact table is:

```text
gold.fact_sales
```

It contains:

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

The `total_amount` field is calculated as:

```text
quantity × unit_price
```

---

### Analytics Layer

The Analytics schema contains reusable SQL views for reporting.

Example views:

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

These views provide a reusable semantic/reporting layer for dashboards and downstream analytics.

---

### Data Quality Layer

The Data Quality schema stores pipeline quality checks.

Example table:

```text
dq.data_quality_summary
```

The data quality layer checks:

- Completeness
- Validity
- Uniqueness
- Consistency
- Accuracy
- Timeliness
- Reconciliation

Example checks:

| Dimension | Example Check |
|---|---|
| Completeness | order_date should not be missing |
| Validity | customer_id should exist in customer master |
| Uniqueness | order_id should be unique |
| Consistency | customer email should contain @ |
| Accuracy | total_amount should equal quantity × unit_price |
| Timeliness | order_date should not be in the future |
| Reconciliation | Bronze count should equal Silver valid + rejected count |

The data quality output is saved both to PostgreSQL and CSV:

```text
dq.data_quality_summary
data/processed/data_quality_summary.csv
```

---

## Project Structure

```text
retail_data_warehouse_project/
│
├── data/
│   ├── raw/
│   │   ├── customers.csv
│   │   ├── products.csv
│   │   ├── stores.csv
│   │   ├── orders.csv
│   │   └── order_items.csv
│   │
│   ├── raw_backup_small/
│   │   └── original small sample CSV files
│   │
│   └── processed/
│       ├── total_revenue.csv
│       ├── average_order_value.csv
│       ├── revenue_by_product.csv
│       ├── revenue_by_category.csv
│       ├── revenue_by_store.csv
│       ├── top_customers.csv
│       ├── monthly_revenue.csv
│       ├── revenue_by_payment_method.csv
│       ├── gold_summary.csv
│       ├── reconciliation_summary.csv
│       └── data_quality_summary.csv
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
│   └── postgres_create_views.sql
│
├── src/
│   ├── config.py
│   ├── database.py
│   ├── generate_sample_data.py
│   ├── bronze_load.py
│   ├── silver_validation.py
│   ├── gold_transform.py
│   ├── postgres_sql_views.py
│   ├── postgres_data_quality.py
│   ├── postgres_analytics.py
│   └── dashboard.py
│
├── .env.example
├── .gitignore
├── README.md
├── requirements.txt
├── run_postgres_pipeline.sh
├── run_dashboard.sh
├── run_project.sh
└── run_postgres_*.sh
```

---

## Data Sources

The project uses five raw CSV files:

| File | Description |
|---|---|
| customers.csv | Customer master data |
| products.csv | Product master data |
| stores.csv | Store master data |
| orders.csv | Order-level transaction data |
| order_items.csv | Product-level order line data |

The project also includes a synthetic data generator:

```text
src/generate_sample_data.py
```

This script can generate a larger realistic dataset:

```text
customers.csv       ~1,500 rows
products.csv        ~200 rows
stores.csv          ~50 rows
orders.csv          ~50,000 rows
order_items.csv     ~80,000 rows
```

The generated data intentionally includes data quality issues such as missing dates, invalid IDs, duplicate IDs, negative quantities, and invalid email formats.

---

## Environment Variables

PostgreSQL credentials should be provided through environment variables rather than hardcoded in source code.

Create a local `.env` file if needed, but do not commit it to GitHub.

Use `.env.example` as a template:

```env
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=retail_dw
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_postgres_password
```

For local terminal usage, export your password before running the pipeline:

```bash
export POSTGRES_PASSWORD="your_actual_password"
```

---

## Setup Instructions

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd retail_data_warehouse_project
```

### 2. Install dependencies

```bash
python3 -m pip install -r requirements.txt
```

### 3. Start PostgreSQL

Make sure PostgreSQL is running locally on port `5432`.

Check connection:

```bash
psql -U postgres -d retail_dw
```

### 4. Create database and schemas

Inside PostgreSQL, create the database if it does not already exist:

```sql
CREATE DATABASE retail_dw;
```

Connect to the database:

```sql
\c retail_dw
```

Create schemas:

```sql
CREATE SCHEMA IF NOT EXISTS bronze;
CREATE SCHEMA IF NOT EXISTS silver;
CREATE SCHEMA IF NOT EXISTS gold;
CREATE SCHEMA IF NOT EXISTS analytics;
CREATE SCHEMA IF NOT EXISTS dq;
```

Exit psql:

```sql
\q
```

### 5. Set PostgreSQL password locally

```bash
export POSTGRES_PASSWORD="your_actual_password"
```

### 6. Test PostgreSQL connection from Python

```bash
python3 src/database.py
```

Expected output:

```text
Successfully connected to PostgreSQL database: retail_dw
```

---

## How to Generate Synthetic Data

To generate the larger synthetic dataset:

```bash
python3 src/generate_sample_data.py
```

This writes fresh CSV files into:

```text
data/raw/
```

Before generating new data, the original small sample files can be backed up in:

```text
data/raw_backup_small/
```

---

## How to Run the PostgreSQL Pipeline

Run the full PostgreSQL pipeline:

```bash
./run_postgres_pipeline.sh
```

This executes:

```text
Step 1: Bronze load
Step 2: Silver validation
Step 3: Gold transformation
Step 4: SQL views creation
Step 5: Data quality checks
Step 6: Analytics CSV exports
```

The script stops immediately if any step fails.

---

## How to Run Individual Pipeline Layers

Run Bronze only:

```bash
./run_postgres_bronze.sh
```

Run Silver only:

```bash
./run_postgres_silver.sh
```

Run Gold only:

```bash
./run_postgres_gold.sh
```

Create analytics views:

```bash
./run_postgres_views.sh
```

Run data quality checks:

```bash
./run_postgres_data_quality.sh
```

Export analytics CSVs:

```bash
./run_postgres_analytics.sh
```

---

## How to Run the Dashboard

After running the PostgreSQL pipeline, start the Streamlit dashboard:

```bash
./run_dashboard.sh
```

Or run directly:

```bash
python3 -m streamlit run src/dashboard.py
```

The dashboard usually opens at:

```text
http://localhost:8501
```

To run the pipeline and dashboard together:

```bash
./run_project.sh
```

---

## Dashboard Features

The Streamlit dashboard shows:

- Total revenue
- Average order value
- Total orders
- Total quantity sold
- Top N products by revenue
- Revenue by category
- Top N stores by revenue
- Revenue by payment method
- Monthly revenue trend
- Top customers
- Data quality check status
- Layer reconciliation summary

The dashboard is designed for larger datasets using Top N controls and expandable detail tables.

---

## Analytics Output Files

The PostgreSQL analytics layer exports dashboard-ready CSV files to:

```text
data/processed/
```

Output files include:

| File | Description |
|---|---|
| total_revenue.csv | Overall revenue |
| average_order_value.csv | Average order value |
| revenue_by_product.csv | Product-level revenue |
| revenue_by_category.csv | Category-level revenue |
| revenue_by_store.csv | Store-level revenue |
| top_customers.csv | Customer spending summary |
| monthly_revenue.csv | Monthly revenue trend |
| revenue_by_payment_method.csv | Payment method revenue |
| gold_summary.csv | Gold layer summary |
| reconciliation_summary.csv | Bronze/Silver/Gold reconciliation |
| data_quality_summary.csv | Data quality checks |

---

## Reconciliation Checks

The project includes reconciliation views to confirm that records are not silently lost between layers.

Example checks:

```text
Bronze orders = Silver valid orders + Silver rejected orders

Bronze order items = Silver valid order items + Silver rejected order items

Silver valid order items = Gold fact_sales rows
```

These checks are exposed through:

```text
analytics.vw_reconciliation_summary
```

and exported as:

```text
data/processed/reconciliation_summary.csv
```

---

## Legacy SQLite Version

The project originally started as a SQLite-based ETL pipeline.

The older SQLite version has been moved to:

```text
legacy_sqlite/
```

The main production-style version is now the PostgreSQL pipeline.

Use:

```bash
./run_postgres_pipeline.sh
```

for the current version.

---

## Skills Demonstrated

This project demonstrates:

- Python ETL pipeline development
- PostgreSQL data warehousing
- Medallion Architecture
- Bronze/Silver/Gold data modelling
- Incremental loading
- Data validation
- Rejected record handling
- Data quality checks
- Reconciliation checks
- Star schema modelling
- Fact and dimension table design
- SQL analytics views
- SQLAlchemy database connectivity
- CSV output generation
- Streamlit dashboarding
- Shell scripting
- Environment variable based configuration
- Git/GitHub project management
- Portfolio-ready documentation

---

## Future Improvements

Possible future enhancements:

- Dockerise PostgreSQL and the pipeline
- Add Apache Airflow orchestration
- Add pytest unit tests
- Add GitHub Actions CI checks
- Add dbt models for SQL transformations
- Add Slowly Changing Dimension Type 2 logic
- Add API ingestion
- Add streaming ingestion using Kafka
- Deploy the Streamlit dashboard
- Add PostgreSQL indexes and performance tuning
- Add production-style logging tables

---

## Explanation

A concise explanation of this project:

> I built a PostgreSQL-based retail data warehouse pipeline following Medallion Architecture. The pipeline ingests raw CSV files into a Bronze schema, validates and separates clean and rejected records in Silver, transforms validated data into Gold dimension and fact tables, creates reusable analytics SQL views, runs data quality and reconciliation checks, exports dashboard-ready CSV files, and visualises insights through a Streamlit dashboard. I also implemented incremental Bronze loading for transactional tables and used environment variables for secure database configuration.

---

## Project Summary

This project simulates a real-world retail data engineering pipeline.

It demonstrates how raw operational data can be ingested, validated, transformed, reconciled, and served for analytics using a PostgreSQL-based Medallion Architecture.

The final output is a working mini retail data warehouse with analytics views, data quality monitoring, CSV reporting outputs, and an interactive dashboard.
