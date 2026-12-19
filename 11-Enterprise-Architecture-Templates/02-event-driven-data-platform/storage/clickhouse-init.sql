-- ClickHouse analytics sink using ReplacingMergeTree(event_ts_ms)
-- Tolerates at-least-once Kafka/Flink redelivery via idempotent deduplication,
-- offloading heavy analytical queries from OLTP core databases.

CREATE DATABASE IF NOT EXISTS group_analytics;

CREATE TABLE IF NOT EXISTS group_analytics.unified_events
(
    event_id            String,
    idempotency_key     String,
    group_uuid          UUID,
    subsidiary          LowCardinality(String),  -- GAME | WALLET | CINEMA
    game_uid            Nullable(String),
    wallet_id           Nullable(String),
    ticket_no           Nullable(String),
    event_type          LowCardinality(String),
    member_tier         LowCardinality(String),
    region_code         LowCardinality(String),
    currency            LowCardinality(String),
    amount_minor        Int64,
    channel             LowCardinality(String),
    risk_tag            LowCardinality(String),
    enrichment_status   LowCardinality(String),  -- ENRICHED | DEGRADED
    event_ts_ms         Int64,
    event_time          DateTime64(3) MATERIALIZED fromUnixTimestamp64Milli(event_ts_ms),
    ingested_at         DateTime DEFAULT now()
)
ENGINE = ReplacingMergeTree(event_ts_ms)
PARTITION BY toYYYYMM(fromUnixTimestamp64Milli(event_ts_ms))
ORDER BY (subsidiary, group_uuid, idempotency_key)
-- Hot/cold tiering needs a server-side storage policy that defines volume 'cold_archive'.
-- Without it CREATE TABLE fails, so enable these two lines only after configuring the policy:
--   TTL event_time + INTERVAL 90 DAY TO VOLUME 'cold_archive'
--   SETTINGS storage_policy = 'hot_cold', index_granularity = 8192;
SETTINGS index_granularity = 8192;

-- Example deduplicated query view using FINAL or argMax for exact reporting
CREATE VIEW IF NOT EXISTS group_analytics.v_unified_events_dedup AS
SELECT
    subsidiary,
    group_uuid,
    idempotency_key,
    argMax(event_type, event_ts_ms)        AS event_type,
    argMax(amount_minor, event_ts_ms)      AS amount_minor,
    argMax(enrichment_status, event_ts_ms) AS enrichment_status,
    max(event_ts_ms)                       AS latest_event_ts_ms
FROM group_analytics.unified_events
GROUP BY subsidiary, group_uuid, idempotency_key;

-- Cold data archive contract: Spark batch job exports partitions older than 90 days
-- to S3/MinIO Parquet: s3://group-datalake/parquet/unified_events/year=YYYY/month=MM/
