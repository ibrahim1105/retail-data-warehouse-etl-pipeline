CREATE SCHEMA IF NOT EXISTS dq;


CREATE TABLE IF NOT EXISTS dq.pipeline_reconciliation_audit (
    audit_id BIGSERIAL PRIMARY KEY,
    audit_timestamp TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    pipeline_name TEXT NOT NULL,
    entity_name TEXT NOT NULL,
    source_layer TEXT NOT NULL,
    target_layer TEXT NOT NULL,
    source_count BIGINT NOT NULL,
    target_count BIGINT NOT NULL,
    difference_count BIGINT NOT NULL,
    reconciliation_status TEXT NOT NULL,
    details TEXT
);


CREATE OR REPLACE PROCEDURE dq.refresh_pipeline_reconciliation_audit()
LANGUAGE plpgsql
AS $$
BEGIN

    INSERT INTO dq.pipeline_reconciliation_audit (
        pipeline_name,
        entity_name,
        source_layer,
        target_layer,
        source_count,
        target_count,
        difference_count,
        reconciliation_status,
        details
    )
    SELECT
        'retail_data_warehouse_pipeline' AS pipeline_name,
        'orders' AS entity_name,
        'bronze' AS source_layer,
        'silver' AS target_layer,
        bronze_count AS source_count,
        silver_total_count AS target_count,
        bronze_count - silver_total_count AS difference_count,
        reconciliation_status,
        'Bronze orders should equal Silver valid orders plus Silver rejected orders.' AS details
    FROM analytics.vw_reconciliation_summary
    WHERE entity_name = 'orders';


    INSERT INTO dq.pipeline_reconciliation_audit (
        pipeline_name,
        entity_name,
        source_layer,
        target_layer,
        source_count,
        target_count,
        difference_count,
        reconciliation_status,
        details
    )
    SELECT
        'retail_data_warehouse_pipeline' AS pipeline_name,
        'order_items' AS entity_name,
        'bronze' AS source_layer,
        'silver' AS target_layer,
        bronze_count AS source_count,
        silver_total_count AS target_count,
        bronze_count - silver_total_count AS difference_count,
        reconciliation_status,
        'Bronze order items should equal Silver valid order items plus Silver rejected order items.' AS details
    FROM analytics.vw_reconciliation_summary
    WHERE entity_name = 'order_items';


    INSERT INTO dq.pipeline_reconciliation_audit (
        pipeline_name,
        entity_name,
        source_layer,
        target_layer,
        source_count,
        target_count,
        difference_count,
        reconciliation_status,
        details
    )
    SELECT
        'retail_data_warehouse_pipeline' AS pipeline_name,
        'silver_to_gold_sales' AS entity_name,
        'silver' AS source_layer,
        'gold' AS target_layer,
        bronze_count AS source_count,
        silver_total_count AS target_count,
        bronze_count - silver_total_count AS difference_count,
        reconciliation_status,
        'Silver valid order items should equal Gold fact_sales rows.' AS details
    FROM analytics.vw_reconciliation_summary
    WHERE entity_name = 'silver_to_gold_sales';

END;
$$;


CREATE OR REPLACE VIEW dq.vw_latest_reconciliation_audit AS
WITH latest_run AS (
    SELECT MAX(audit_timestamp) AS latest_audit_timestamp
    FROM dq.pipeline_reconciliation_audit
)
SELECT
    audit_id,
    audit_timestamp,
    pipeline_name,
    entity_name,
    source_layer,
    target_layer,
    source_count,
    target_count,
    difference_count,
    reconciliation_status,
    details
FROM dq.pipeline_reconciliation_audit
WHERE audit_timestamp = (
    SELECT latest_audit_timestamp
    FROM latest_run
);


CREATE OR REPLACE VIEW dq.vw_reconciliation_audit_summary AS
SELECT
    pipeline_name,
    entity_name,
    reconciliation_status,
    COUNT(*) AS run_count,
    MAX(audit_timestamp) AS latest_audit_timestamp
FROM dq.pipeline_reconciliation_audit
GROUP BY
    pipeline_name,
    entity_name,
    reconciliation_status;