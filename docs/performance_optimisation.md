# PostgreSQL Performance Optimisation Notes

## Indexing Strategy

Indexes were added to improve performance for:

- Join keys
- Filter columns
- Analytics grouping columns
- SCD Type 2 current-record lookups
- Reconciliation and audit queries

## Main Indexed Areas

### Bronze Layer

Indexes support incremental loading and validation checks.

Examples:

- `bronze.stg_orders(order_id)`
- `bronze.stg_order_items(order_item_id)`
- `bronze.stg_order_items(product_id)`

### Silver Layer

Indexes support Gold transformation joins.

Examples:

- `silver.valid_orders(order_id)`
- `silver.valid_order_items(order_id)`
- `silver.valid_order_items(product_id)`

### Gold Layer

Indexes support analytics views and dashboard queries.

Examples:

- `gold.fact_sales(product_id)`
- `gold.fact_sales(store_id)`
- `gold.fact_sales(order_date)`
- `gold.fact_sales(product_id, order_date)`

### SCD Type 2

Indexes support current customer lookups and future date-range joins.

Examples:

- `gold.dim_customers_scd2(customer_id, is_current)`
- `gold.dim_customers_scd2(customer_id, effective_from, effective_to)`

## PostgreSQL Statistics

The pipeline runs `ANALYZE` after index creation to update PostgreSQL statistics.

This helps the query optimiser choose better execution plans.

## Performance Validation

Performance can be checked using:

```sql
EXPLAIN ANALYZE
SELECT
    p.product_name,
    SUM(f.total_amount) AS total_revenue
FROM gold.fact_sales f
JOIN gold.dim_products p
    ON f.product_id = p.product_id
GROUP BY p.product_name
ORDER BY total_revenue DESC
LIMIT 10;