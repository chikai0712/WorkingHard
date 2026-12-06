# 05 — Token 計算與計費專案（Token Accounting & Metering）初始規格與設計草案

> 狀態：Phase 0 — 計量口徑與計費模型（Draft v0.1）
> Planning 目錄：[CONTEXT.md](./.planning/CONTEXT.md) ｜ [ROADMAP.md](./.planning/ROADMAP.md) ｜ [STATE.md](./.planning/STATE.md)

---

## 1. 架構定位

本專案建立企業級 AI FinOps 的**Token 精準計量、成本核算與分帳治理系統（Token Accounting, Metering & Chargeback）**。目標是把每一筆流經 `04-ai-gateway`（以及批次作業）的 AI 呼叫，準確轉換為可稽核的 Token 明細與金額帳本，支援多維度成本歸屬（部門 / 團隊 / 專案 / 應用 / 使用者 / 模型）、預算預警與對帳。

### 涵蓋範圍

1. **精準 Token 計量引擎（Accurate Token Metering）**：
   - 完整區分計費維度：`input_tokens`、`output_tokens`、`cached_input_tokens`、`cache_write_tokens`、`reasoning_tokens`、`embedding_tokens`、以及多模態單位（圖片/音訊/影片換算）。
   - **串流與異常補算（Streaming & Disconnect Fallback）**：當 SSE 串流中途斷線或上游未回傳 `usage` 時，透過對應模型 Tokenizer（tiktoken / Hugging Face tokenizer / 估計係數）進行補償計算並標記 `metering_source = estimated`。
   - **冪等去重（Idempotency）**：以 `request_id` 防止網路重試造成重複計帳。
2. **版本化費率卡（Versioned Pricing / Rate Card）**：
   - 支援外部商業 API 隨時間變動的階梯價（例如長上下文 >128K/200K 不同單價、Prompt Caching 折扣、Batch API 50% 折扣）。
   - 支援**自建 LLM（`02-llm-planning` + `03-gpu-replanning`）的內部成本換算**（將 GPU 折舊、電費、機房/雲端租金與平均利用率換算為內部參考每百萬 Token 單價，方便與外部 API 橫向比較 TCO）。
   - 費率附帶 `effective_from` / `effective_to`，重算歷史帳單時不失真。
3. **多租戶歸屬與帳本（Attribution & Ledger）**：
   - 依 `org_id / department / team / project / app / user / env` 彙總日/週/月帳本。
   - 支援 Showback（成本可視化報表）與 Chargeback（內部轉帳/對外計費帳單匯出 CSV / API）。
4. **預算控管、異常偵測與對帳（Budget, Anomaly & Reconciliation）**：
   - 即時累計用量，達 50% / 80% / 100% 發送通知（Slack / Teams / Email / Webhook），必要時觸發 `04-ai-gateway` 限流、降級或熔斷。
   - 成本尖峰異常偵測（如 Agent 進入無窮迴圈爆量燒 Token）。
   - 月底與上游商業帳單（OpenAI / Anthropic / AWS CUR / GCP Billing）自動對帳並產出差異報告（Variance Report）。

---

## 2. 參考架構圖

```mermaid
flowchart LR
    GW["04-ai-gateway<br/>Usage Event Stream"] --> ING["Ingestion & Dedup Worker<br/>(request_id 冪等 / Tokenizer 補算)"]

    subgraph Core["Token Accounting Core"]
        RAW["Raw Usage Ledger<br/>(Postgres / TimescaleDB / ClickHouse)"]
        RATE["Versioned Rate Card DB<br/>(外部 API 費率 + 自建 GPU 成本模型)"]
        CALC["Pricing & Aggregation Engine<br/>(小時/日/月帳本彙總)"]
        BUD["Budget & Anomaly Guard<br/>(即時配額 / 爆量偵測)"]
        RECON["Billing Reconciliation<br/>(對帳上游商業帳單)"]
    end

    ING --> RAW
    RAW --> CALC
    RATE --> CALC
    ING --> BUD
    BUD -->|"告警通知"| ALERT["Slack / Email / Webhook"]
    BUD -.->|"超限策略回寫"| GW
    CALC --> DASH["FinOps Dashboard / API<br/>(Showback / Chargeback 報表)"]
    CALC --> RECON
```

---

## 3. 核心資料模型草案（Usage Event Schema v0.1）

```json
{
  "request_id": "req_01J...",
  "timestamp": "2026-12-03T09:10:00Z",
  "tenant": {
    "org_id": "corp",
    "department": "platform-eng",
    "team": "sre",
    "project": "aiops-assistant",
    "app_id": "incident-bot",
    "user_id": "u_ckchiu",
    "env": "prod"
  },
  "model": {
    "alias": "corp-coding",
    "provider": "self-hosted-vllm",
    "actual_model": "qwen2.5-coder-32b-instruct-fp8",
    "is_self_hosted": true
  },
  "usage": {
    "input_tokens": 2450,
    "cached_input_tokens": 1800,
    "cache_write_tokens": 0,
    "output_tokens": 620,
    "reasoning_tokens": 0,
    "total_tokens": 3070,
    "metering_source": "upstream_reported"
  },
  "execution": {
    "streaming": true,
    "status": "success",
    "http_status": 200,
    "latency_ms": 1840,
    "ttft_ms": 310
  }
}
```

---

## 4. 技術選型清單（候選比較）

| 領域 | 候選方案 | 優勢 | 適用場景 / 備註 |
|------|---------|------|----------------|
| **資料接收管線** | **Redis Streams / Kafka / NATS JetStream** vs 直接 HTTP Webhook | 訊息佇列可削峰填谷、避免計費服務重啟導致漏單，且不拖慢 Gateway 回應 | 生產環境建議非同步 Queue（Redis Streams 輕量好起步） |
| **帳本與分析資料庫** | **PostgreSQL (+ TimescaleDB)** vs **ClickHouse** | Postgres/TimescaleDB 兼顧交易一致性、費率關聯查詢與百萬級時序彙總；ClickHouse 適合億級超高吞吐分析 | 中小至中大型企業建議先用 **PostgreSQL + TimescaleDB** |
| **計算與 API 服務** | **Go** vs **Python (FastAPI)** | Python 生態直接支援 `tiktoken` / `transformers` Tokenizer；Go 高併發效能佳 | 若需大量本地 Tokenizer 補算，Python 或 Go+Python Worker 混用最順手 |
| **計費精準度** | **Decimal / 整數微美元（micro-USD / `1e-6`）** | 避免浮點數誤差導致對帳差異 | 金額欄位嚴禁使用 `FLOAT`/`DOUBLE`，必用 `NUMERIC(18,8)` 或 `BIGINT` 微美元 |
| **視覺化與報表** | Grafana / Metabase / 自建 Web Dashboard (Next.js) | Grafana/Metabase 快速上線；自建 UI 可整合預算申請與自助 Key 管理 | MVP 可先接 Grafana/Metabase + REST API，後續視需要做專屬入口 |

---

## 5. 待決策項目（Open Decisions）

- [ ] **D1 — 專案目標定位**：是純**內部成本分攤（Showback / Chargeback）**，還是包含**對外客戶計費（SaaS Metering / 儲值扣點）**？
- [ ] **D2 — 預先估算 vs 事後實算**：是否需要提供「請求前預估 Token 與預算預扣（Pre-flight Estimation / Reserve & Settle）」，還是以「請求後實際 Usage 記帳 + 準即時熔斷」為主？
- [ ] **D3 — 自建 GPU 成本計價公式**：自建模型要如何換算成內部 Token 單價？（例如：固定參考單價、按月 GPU 折舊+電費依總 Token 均攤、或僅記 Token 數量不折算金額？）
- [ ] **D4 — 帳務保留與稽核年限**：原始請求級明細（Raw Usage Ledger）與彙總帳本各自需保存多久（如 90 天 / 1 年 / 5 年）？
- [ ] **D5 — 異常判定與告警通道**：短時間爆量（如 5 分鐘超過平均 5 倍或單一 Key 單日破門檻）要通知到哪裡（Slack / Teams / Telegram / Email），是否允許自動暫停 Key？

---

## 6. 跨專案介面定義

| 對接子專案 | 本專案提供什麼 | 需要對方提供什麼 |
|-----------|--------------|----------------|
| `01-ai-infrastructure` | DB 容量規劃、備份保留期與監控指標需求 | Postgres/TimescaleDB、Queue 與告警通道底座 |
| `02-llm-planning` | 各模型實際 Token 分布、長上下文比例與成本效率分析 | 模型 Tokenizer 對應資訊與推論效能基線 |
| `03-gpu-replanning` | 各部門/專案用量佔比與尖峰需求趨勢 | 自建 GPU 單卡小時成本（折舊+電費+維運）基準 |
| `04-ai-gateway` | 預算狀態查詢 API / 超額事件通知（限流/降級/阻斷） | 標準化且具 `request_id` 的 Usage Event Stream |
