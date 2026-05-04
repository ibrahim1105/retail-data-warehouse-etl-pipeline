# Retail Data Warehouse ETL Pipeline

## Project Overview

This project is an end-to-end ETL and data warehousing pipeline for a retail sales business.

The pipeline extracts raw CSV data, loads it into staging tables, validates data quality, transforms valid records into a star schema, runs SQL analytics queries, exports reporting outputs as CSV files, logs pipeline execution, and displays the final results in an interactive Streamlit dashboard.

The project is built using Python, pandas, SQLite, SQL, and Streamlit.

---

## Business Problem

A retail company receives sales data from multiple source files, including customers, products, stores, orders, and order items.

The raw data may contain quality issues such as missing dates, invalid customer IDs, invalid store IDs, invalid product IDs, and negative quantities.

The goal of this project is to build a reliable data pipeline that:

- Loads raw source files into a database
- Validates data quality
- Separates valid and rejected records
- Builds analytics-ready warehouse tables
- Produces business reporting outputs
- Logs pipeline execution for monitoring and debugging
- Displays final business KPIs and charts in a dashboard

---

## Tools and Technologies

- Python
- pandas
- SQLite
- SQL
- Streamlit
- VS Code
- CSV files
- Shell scripts

---

## Project Architecture

```text
Raw CSV Files
    ↓
Staging Tables
    ↓
Validation Layer
    ↓
Transformation Layer
    ↓
Data Warehouse Tables
    ↓
Analytics Queries
    ↓
CSV Reporting Outputs
    ↓
Streamlit Dashboard
```

---

## Folder Structure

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
│   └── processed/
│       ├── total_revenue.csv
│       ├── revenue_by_product.csv
│       ├── revenue_by_category.csv
│       ├── revenue_by_store.csv
│       ├── top_customers.csv
│       ├── monthly_revenue.csv
│       ├── revenue_by_payment_method.csv
│       └── average_order_value.csv
│
├── logs/
│   └── pipeline.log
│
├── sql/
│
├── src/
│   ├── config.py
│   ├── main.py
│   ├── validate.py
│   ├── transform.py
│   ├── analytics.py
│   └── dashboard.py
│
├── .gitignore
├── README.md
├── requirements.txt
├── run_pipeline.sh
└── run_dashboard.sh
```

---

## Data Sources

The project uses five raw CSV files.

### 1. customers.csv

Contains customer master data.

Example columns:

```text
customer_id
customer_name
email
city
country
signup_date
```

### 2. products.csv

Contains product master data.

Example columns:

```text
product_id
product_name
category
unit_price
```

### 3. stores.csv

Contains store master data.

Example columns:

```text
store_id
store_name
city
country
```

### 4. orders.csv

Contains order-level transaction data.

Example columns:

```text
order_id
customer_id
store_id
order_date
payment_method
```

### 5. order_items.csv

Contains product-level order details.

Example columns:

```text
order_item_id
order_id
product_id
quantity
```

---

## Pipeline Stages

### 1. Extract and Staging

The pipeline reads raw CSV files from:

```text
data/raw/
```

Each raw file is loaded into a SQLite staging table.

| Source File | Staging Table |
|---|---|
| customers.csv | stg_customers |
| products.csv | stg_products |
| stores.csv | stg_stores |
| orders.csv | stg_orders |
| order_items.csv | stg_order_items |

The staging layer preserves the raw source data before validation and transformation.

---

### 2. Data Validation

The validation layer checks the quality and consistency of the staging data.

Validation rules include:

| Table | Validation Rule |
|---|---|
| orders | order_date must not be missing |
| orders | customer_id must exist in customers |
| orders | store_id must exist in stores |
| order_items | order_id must exist in valid orders |
| order_items | product_id must exist in products |
| order_items | quantity must be greater than zero |

The validation process creates four tables:

```text
valid_orders
valid_order_items
rejected_orders
rejected_order_items
```

Rejected records are saved separately with a rejection reason.

This makes the pipeline auditable and easier to debug.

---

### 3. Transformation Layer

The transformation layer creates clean dimension and fact tables.

Final warehouse tables:

```text
dim_customers
dim_products
dim_stores
dim_dates
fact_sales
```

#### Dimension Tables

Dimension tables store descriptive business data.

Examples:

- dim_customers
- dim_products
- dim_stores
- dim_dates

#### Fact Table

The fact table stores measurable business events.

The main fact table is:

```text
fact_sales
```

It contains sales transaction details such as:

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

## Star Schema

The final warehouse model follows a simple star schema.

```text
                 dim_customers
                       |
dim_products  —   fact_sales   —  dim_stores
                       |
                   dim_dates
```

This design is suitable for reporting and dashboarding because fact data can be joined with descriptive dimensions.

---

### 4. Analytics Layer

The analytics layer runs SQL queries on the warehouse tables.

It answers business questions such as:

- What is the total revenue?
- Which products generated the highest revenue?
- Which product categories perform best?
- Which stores generate the most sales?
- Which customers spent the most?
- What is the monthly revenue trend?
- Which payment methods generate the most revenue?
- What is the average order value?

---

## Analytics Output Files

Analytics results are exported to:

```text
data/processed/
```

Output files:

| File | Description |
|---|---|
| total_revenue.csv | Overall revenue |
| revenue_by_product.csv | Revenue grouped by product |
| revenue_by_category.csv | Revenue grouped by category |
| revenue_by_store.csv | Revenue grouped by store |
| top_customers.csv | Customers ranked by spending |
| monthly_revenue.csv | Monthly revenue trend |
| revenue_by_payment_method.csv | Revenue by payment method |
| average_order_value.csv | Average order value |

These files can be opened in Excel, used in Power BI/Tableau, or displayed in the Streamlit dashboard.

---

### 5. Dashboard Layer

The project includes an interactive Streamlit dashboard.

The dashboard displays:

- Total revenue
- Average order value
- Total orders
- Total quantity sold
- Revenue by product
- Revenue by category
- Revenue by store
- Monthly revenue trend
- Top customers
- Revenue by payment method

The dashboard reads analytics CSV files from:

```text
data/processed/
```

The dashboard script is located at:

```text
src/dashboard.py
```

---

## Logging

The pipeline writes execution logs to:

```text
logs/pipeline.log
```

The log file records:

- Pipeline start time
- Pipeline end time
- Files processed
- Rows extracted
- Tables loaded
- Validation status
- Rejected record counts
- Transformation status
- Analytics status
- Error details if the pipeline fails

This helps with monitoring and debugging.

---

## Configuration

The project uses a central configuration file:

```text
src/config.py
```

This file stores common project settings such as:

- Raw data folder path
- Processed data folder path
- Database path
- Log file path
- Raw file to staging table mappings
- Analytics output file names

This keeps the project cleaner and avoids hardcoding paths across multiple files.

---

## How to Run the Project

### 1. Open the project folder

Open the project folder in VS Code:

```text
retail_data_warehouse_project
```

### 2. Install dependencies

Run:

```bash
pip3 install -r requirements.txt
```

or:

```bash
python3 -m pip install -r requirements.txt
```

### 3. Run the ETL pipeline

You can run the ETL pipeline directly using:

```bash
python3 src/main.py
```

Or using the helper script:

```bash
./run_pipeline.sh
```

The pipeline will:

1. Load raw CSV files into staging tables
2. Validate data quality
3. Create valid and rejected record tables
4. Build dimension and fact tables
5. Run analytics queries
6. Export CSV outputs
7. Write logs to `logs/pipeline.log`

### 4. Run the Streamlit dashboard

Before running the dashboard, make sure the pipeline has been executed at least once:

```bash
./run_pipeline.sh
```

Then start the dashboard using:

```bash
./run_dashboard.sh
```

Or run it directly:

```bash
python3 -m streamlit run src/dashboard.py
```

The dashboard will usually open at:

```text
http://localhost:8501
```

### 5. Check generated outputs

Analytics CSV files will be created in:

```text
data/processed/
```

This folder will contain analytics CSV outputs such as:

```text
total_revenue.csv
revenue_by_product.csv
revenue_by_category.csv
revenue_by_store.csv
top_customers.csv
monthly_revenue.csv
revenue_by_payment_method.csv
average_order_value.csv
```

### 6. Check pipeline logs

Pipeline logs will be created in:

```text
logs/pipeline.log
```

---

## Data Quality Handling

This project intentionally includes invalid records to demonstrate validation.

Examples of rejected records:

| Issue | Example |
|---|---|
| Invalid customer ID | customer_id C999 does not exist |
| Invalid store ID | store_id S999 does not exist |
| Missing order date | order_date is blank |
| Invalid product ID | product_id P999 does not exist |
| Negative quantity | quantity is less than zero |

Rejected data is not deleted silently. It is stored in rejection tables for investigation.

---

## Final Database Tables

After the pipeline runs, `retail_dw.db` contains the following tables.

### Staging Tables

```text
stg_customers
stg_products
stg_stores
stg_orders
stg_order_items
```

### Validation Tables

```text
valid_orders
valid_order_items
rejected_orders
rejected_order_items
```

### Warehouse Tables

```text
dim_customers
dim_products
dim_stores
dim_dates
fact_sales
```

---

## Analytics Output Files

Analytics results are exported to:

```text
data/processed/
```

| File | Description |
|---|---|
| total_revenue.csv | Overall revenue |
| revenue_by_product.csv | Revenue grouped by product |
| revenue_by_category.csv | Revenue grouped by category |
| revenue_by_store.csv | Revenue grouped by store |
| top_customers.csv | Customers ranked by spending |
| monthly_revenue.csv | Monthly revenue trend |
| revenue_by_payment_method.csv | Revenue by payment method |
| average_order_value.csv | Average order value |

---

## Dashboard

The project includes an interactive Streamlit dashboard located at:

```text
src/dashboard.py
```

The dashboard displays:

- Total revenue
- Average order value
- Total orders
- Total quantity sold
- Revenue by product
- Revenue by category
- Revenue by store
- Monthly revenue trend
- Top customers
- Revenue by payment method

---

## Helper Scripts

The project includes two shell scripts.

### run_pipeline.sh

Runs the full ETL pipeline.

```bash
./run_pipeline.sh
```

Equivalent command:

```bash
python3 src/main.py
```

### run_dashboard.sh

Runs the Streamlit dashboard.

```bash
./run_dashboard.sh
```

Equivalent command:

```bash
python3 -m streamlit run src/dashboard.py
```

---

## GitHub Notes

The `.gitignore` file excludes generated files such as:

```text
retail_dw.db
logs/
data/processed/
__pycache__/
.DS_Store
```

These files can be recreated by running the pipeline.

This keeps the GitHub repository clean and focused on source code, raw sample data, and documentation.

---

## Skills Demonstrated

This project demonstrates:

- ETL pipeline development
- Data extraction from CSV files
- Loading data into SQLite
- Staging table design
- Data validation
- Rejected record handling
- Data transformation using pandas
- Data warehouse modelling
- Star schema design
- Fact and dimension table creation
- SQL analytics
- CSV report generation
- Logging and error handling
- Centralised configuration
- Modular Python project structure
- Streamlit dashboard development
- Shell scripting for project execution
- Portfolio-ready project documentation

---

## Future Improvements

Possible future enhancements:

- Replace SQLite with PostgreSQL
- Add orchestration using Apache Airflow
- Add Docker setup
- Add incremental loading
- Add unit tests
- Add data quality checks using Great Expectations
- Store outputs as Parquet files
- Add Slowly Changing Dimension Type 2 logic for customer history
- Deploy the Streamlit dashboard online
- Connect the warehouse outputs to Power BI or Tableau
- Add CI/CD pipeline checks using GitHub Actions

---

## Project Summary

This project simulates a real-world retail data pipeline.

It takes raw operational sales data, validates it, transforms it into a star schema, produces analytics-ready outputs, and displays business insights through an interactive dashboard.

The final result is a mini retail data warehouse that supports reporting, dashboarding, and data quality monitoring.
