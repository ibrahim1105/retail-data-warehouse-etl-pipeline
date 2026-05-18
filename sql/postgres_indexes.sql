-- =========================================================
-- PostgreSQL Indexes for Retail Data Warehouse
-- =========================================================
-- Purpose:
-- Improve query performance for joins, filters, analytics views,
-- reconciliation checks, and SCD Type 2 lookups.
-- =========================================================


-- =========================================================
-- Bronze Layer Indexes
-- =========================================================

CREATE INDEX IF NOT EXISTS idx_bronze_stg_orders_order_id
ON bronze.stg_orders (order_id);

CREATE INDEX IF NOT EXISTS idx_bronze_stg_orders_customer_id
ON bronze.stg_orders (customer_id);

CREATE INDEX IF NOT EXISTS idx_bronze_stg_orders_store_id
ON bronze.stg_orders (store_id);

CREATE INDEX IF NOT EXISTS idx_bronze_stg_orders_order_date
ON bronze.stg_orders (order_date);

CREATE INDEX IF NOT EXISTS idx_bronze_stg_order_items_order_item_id
ON bronze.stg_order_items (order_item_id);

CREATE INDEX IF NOT EXISTS idx_bronze_stg_order_items_order_id
ON bronze.stg_order_items (order_id);

CREATE INDEX IF NOT EXISTS idx_bronze_stg_order_items_product_id
ON bronze.stg_order_items (product_id);

CREATE INDEX IF NOT EXISTS idx_bronze_stg_customers_customer_id
ON bronze.stg_customers (customer_id);

CREATE INDEX IF NOT EXISTS idx_bronze_stg_products_product_id
ON bronze.stg_products (product_id);

CREATE INDEX IF NOT EXISTS idx_bronze_stg_stores_store_id
ON bronze.stg_stores (store_id);


-- API ingestion table
CREATE INDEX IF NOT EXISTS idx_bronze_exchange_rates_business_key
ON bronze.stg_exchange_rates (
    base_currency,
    target_currency,
    rate_date,
    source_system
);


-- =========================================================
-- Silver Layer Indexes
-- =========================================================

CREATE INDEX IF NOT EXISTS idx_silver_valid_orders_order_id
ON silver.valid_orders (order_id);

CREATE INDEX IF NOT EXISTS idx_silver_valid_orders_customer_id
ON silver.valid_orders (customer_id);

CREATE INDEX IF NOT EXISTS idx_silver_valid_orders_store_id
ON silver.valid_orders (store_id);

CREATE INDEX IF NOT EXISTS idx_silver_valid_orders_order_date
ON silver.valid_orders (order_date);

CREATE INDEX IF NOT EXISTS idx_silver_valid_order_items_order_item_id
ON silver.valid_order_items (order_item_id);

CREATE INDEX IF NOT EXISTS idx_silver_valid_order_items_order_id
ON silver.valid_order_items (order_id);

CREATE INDEX IF NOT EXISTS idx_silver_valid_order_items_product_id
ON silver.valid_order_items (product_id);

CREATE INDEX IF NOT EXISTS idx_silver_rejected_orders_reason
ON silver.rejected_orders (rejection_reason);

CREATE INDEX IF NOT EXISTS idx_silver_rejected_order_items_reason
ON silver.rejected_order_items (rejection_reason);


-- =========================================================
-- Gold Layer Indexes
-- =========================================================

CREATE INDEX IF NOT EXISTS idx_gold_fact_sales_order_id
ON gold.fact_sales (order_id);

CREATE INDEX IF NOT EXISTS idx_gold_fact_sales_order_item_id
ON gold.fact_sales (order_item_id);

CREATE INDEX IF NOT EXISTS idx_gold_fact_sales_customer_id
ON gold.fact_sales (customer_id);

CREATE INDEX IF NOT EXISTS idx_gold_fact_sales_product_id
ON gold.fact_sales (product_id);

CREATE INDEX IF NOT EXISTS idx_gold_fact_sales_store_id
ON gold.fact_sales (store_id);

CREATE INDEX IF NOT EXISTS idx_gold_fact_sales_order_date
ON gold.fact_sales (order_date);

CREATE INDEX IF NOT EXISTS idx_gold_fact_sales_payment_method
ON gold.fact_sales (payment_method);


-- Composite indexes for common analytics access patterns

CREATE INDEX IF NOT EXISTS idx_gold_fact_sales_product_date
ON gold.fact_sales (product_id, order_date);

CREATE INDEX IF NOT EXISTS idx_gold_fact_sales_store_date
ON gold.fact_sales (store_id, order_date);

CREATE INDEX IF NOT EXISTS idx_gold_fact_sales_customer_date
ON gold.fact_sales (customer_id, order_date);


-- Dimension indexes

CREATE INDEX IF NOT EXISTS idx_gold_dim_customers_customer_id
ON gold.dim_customers (customer_id);

CREATE INDEX IF NOT EXISTS idx_gold_dim_products_product_id
ON gold.dim_products (product_id);

CREATE INDEX IF NOT EXISTS idx_gold_dim_products_category
ON gold.dim_products (category);

CREATE INDEX IF NOT EXISTS idx_gold_dim_stores_store_id
ON gold.dim_stores (store_id);

CREATE INDEX IF NOT EXISTS idx_gold_dim_dates_order_date
ON gold.dim_dates (order_date);


-- SCD Type 2 customer dimension indexes

CREATE INDEX IF NOT EXISTS idx_gold_dim_customers_scd2_customer_id
ON gold.dim_customers_scd2 (customer_id);

CREATE INDEX IF NOT EXISTS idx_gold_dim_customers_scd2_current
ON gold.dim_customers_scd2 (customer_id, is_current);

CREATE INDEX IF NOT EXISTS idx_gold_dim_customers_scd2_effective_dates
ON gold.dim_customers_scd2 (customer_id, effective_from, effective_to);


-- =========================================================
-- Data Quality / Audit Indexes
-- =========================================================

CREATE INDEX IF NOT EXISTS idx_dq_data_quality_summary_status
ON dq.data_quality_summary (status);

CREATE INDEX IF NOT EXISTS idx_dq_data_quality_summary_layer
ON dq.data_quality_summary (layer);

CREATE INDEX IF NOT EXISTS idx_dq_reconciliation_audit_timestamp
ON dq.pipeline_reconciliation_audit (audit_timestamp);

CREATE INDEX IF NOT EXISTS idx_dq_reconciliation_audit_entity_status
ON dq.pipeline_reconciliation_audit (entity_name, reconciliation_status);

CREATE INDEX IF NOT EXISTS idx_dq_reconciliation_audit_pipeline_timestamp
ON dq.pipeline_reconciliation_audit (pipeline_name, audit_timestamp);


-- =========================================================
-- Update PostgreSQL table statistics
-- =========================================================

ANALYZE bronze.stg_customers;
ANALYZE bronze.stg_products;
ANALYZE bronze.stg_stores;
ANALYZE bronze.stg_orders;
ANALYZE bronze.stg_order_items;

ANALYZE silver.valid_orders;
ANALYZE silver.valid_order_items;
ANALYZE silver.rejected_orders;
ANALYZE silver.rejected_order_items;

ANALYZE gold.dim_customers;
ANALYZE gold.dim_products;
ANALYZE gold.dim_stores;
ANALYZE gold.dim_dates;
ANALYZE gold.fact_sales;
ANALYZE gold.dim_customers_scd2;

ANALYZE dq.data_quality_summary;
ANALYZE dq.pipeline_reconciliation_audit;