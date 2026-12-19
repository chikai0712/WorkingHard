# 02 — 事件驅動資料中台（低衝擊整合）

核心鐵律：**不砍掉賺錢的舊核心系統、不直接對正式 OLTP 資料庫下重型分析查詢**。

## 四層資料串流架構

```mermaid
flowchart LR
    MySQL["MySQL Read Replica\n(Binlog ROW + Incremental Snapshot)"] --> Debezium["Debezium CDC"]
    MSSQL["MS SQL\n(獨立 Filegroup CDC + 位點錨定)"] --> Debezium
    Debezium --> Kafka["Kafka + Schema Registry\n(Group_UUID 映射 + Claim-Check 80% 預帶欄位)"]
    Kafka --> Flink["Flink Async I/O\n(keyBy + unorderedWait + timeout() 防重啟)"]
    Flink <--> Redis["Lettuce 非同步 Redis\n(短超時 Fail-Open / TTL 隨機抖動 / Null Cache)"]
    Flink -->|非阻塞 tryAcquirePermission()| CB["Resilience4j 獨立斷路器\ncb-game / cb-wallet / cb-cinema"]
    CB -->|Healthy| Origin["子公司回源 API (ACL)"]
    Flink -->|正常事件| CH["ClickHouse\n(ReplacingMergeTree 時間戳去重)"]
    Flink -->|DEGRADED 事件| Retry["Retry Topic + 人工複檢"]
    CH -->|冷資料歸檔| Lake["Data Lake (Spark / Parquet)"]
```

---

## 「高失敗率／大量回源」根因與對策矩陣

| 根因分類 | 典型現象 | 架構對策（本範本對應位置） |
| :--- | :--- | :--- |
| **下游維護 / 5xx / DB 鎖表** | 單一子公司 API 延遲飆升拖垮整體 Flink Pipeline | `SubsidiaryCircuitBreakerRegistry`（每子公司獨立實例 `cb-game`、`cb-wallet`、`cb-cinema`）＋ 非阻塞 `tryAcquirePermission()` ＋ 輸出 `DEGRADED` 至 Retry Topic |
| **重試風暴（Retry Storm）** | 超時後大量同步重試放大故障 | Flink 覆寫 `timeout()` 不觸發 Job 重啟；Retry Topic 採指數退避＋冷卻期＋漸進放量 |
| **快取雪崩（Cache Avalanche）** | 大量 Key 同秒過期瞬間打爆回源 | `TTL = base_ttl + random_jitter`（±20% 隨機抖動） |
| **冷快取風暴（Cold Cache）** | CDN 切換或 Redis 重啟後全量未命中 | Origin Shield ＋ 啟動預熱 ＋ 單飛/限流保護 |
| **Hot Key 擊穿** | 爆款活動單一商品／活動 Key 失效 | 本地 L1 短快取（1–3s）＋ 邏輯過期非同步續約 |
| **惡意穿透（Cache Penetration）** | 隨機無效參數或不存在 ID 繞過快取直打 DB | **Null Cache**（空值短 TTL 快取）＋ 忽略無意義 Query String ＋ 布隆過濾器 |
| **Claim-Check 欄位不足** | 幾乎每筆事件仍須回源查表 | Avro Event 預帶 ~80% 高頻判別欄位（等級、區域、狀態、金額、渠道），大幅降低回源率 |

---

## 範本檔案索引

- [`docker-compose.yml`](./docker-compose.yml)：本地一鍵啟動 Kafka、Schema Registry、Debezium、Redis、Flink、ClickHouse 範本
- [`cdc/debezium-mysql-replica.json`](./cdc/debezium-mysql-replica.json)：MySQL Read Replica Binlog（Row）＋ Incremental Snapshot
- [`cdc/debezium-mssql-filegroup.json`](./cdc/debezium-mssql-filegroup.json)：MS SQL 獨立 Filegroup CDC ＋ 位點錨定
- [`schemas/group-event-claim-check.avsc`](./schemas/group-event-claim-check.avsc)：`Group_UUID` 統一映射與 80% 預帶欄位 Avro Schema
- [`flink-async-enricher/`](./flink-async-enricher/)：Flink Async I/O + Lettuce + Resilience4j Java 服務骨架
- [`storage/clickhouse-init.sql`](./storage/clickhouse-init.sql)：ClickHouse `ReplacingMergeTree` 去重表與冷資料歸檔策略
- [`simulator/resilient_enricher_sim.py`](./simulator/resilient_enricher_sim.py) ＋ [`simulator/test_resilient_enricher.py`](./simulator/test_resilient_enricher.py)：可直接在本地跑的韌性回源與故障隔離驗證程式
