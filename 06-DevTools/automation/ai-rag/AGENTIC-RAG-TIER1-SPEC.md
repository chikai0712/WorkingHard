# Agentic RAG Tier 1 落地規格書（LangGraph + pgvector + Redis + Cloud LLM API）

> **對應專案**：`06-DevTools/automation/ai-rag/`（整合 `08-Database/DB-Automation/ai-rag/` 知識源）  
> **對應 Phase**：`06-DevTools/.planning/ROADMAP.md` — Phase 7（Tier 1 Agentic RAG 升級）  
> **目標規模**：檔位 1（MVP / 小團隊，10~50 人，併發 < 5 QPS，文件與事件摘要 < 10 萬 chunks）  
> **治理原則**：Recommendation-Only（只讀取證與給建議，不自動執行 Production Action）

---

## 1. 升級定位與相容性

Phase 6 已完成本地 RAG Foundation（`ingest → sanitize → validate → chunk → embed → write_pgvector → ingest_db_summaries`）與 Control Plane `Output Contract`。  
Phase 7 保留既有資料治理與前處理邊界，將「單跳關鍵字檢索」升級為 **受控的 Agentic RAG 閉環**：

- **前處理不重寫**：沿用 `ingest_documents.py`、`sanitize_records.py`、`validate_metadata.py`、`emit_chunks.py` 與 `08-Database/DB-Automation/ai-rag/ingest_db_summaries.py`。
- **向量與檢索升級**：由本地 JSON keyword-overlap 升級為 **PostgreSQL (`pgvector`) 混合檢索（Dense Vector + Full-Text Keyword + RRF 融合 + Metadata 硬過濾）**。
- **編排升級**：導入 **LangGraph 6 節點受控狀態機**，具備意圖路由、子查詢拆解、證據評分（Grader）、查詢改寫（Query Rewrite，上限 2 次）、強制引用（Citation）與低信心降級（Fallback）。
- **模型分層路由（Cloud LLM API）**：Router / Grader / Rewrite 走快速低成本小模型，最終 Synthesizer 走強推理大模型；同時內建 **Mock / Dry-Run Provider**，無 API Key 也能完成單元測試與 CI 驗證。

---

## 2. 部署拓樸與資源配額（M3 24GB PoC 極簡預設 / 可升檔位 1）

- **PoC 目標硬體**：**MacBook M3 24GB**（或 `4C / 16GB` VM），預設僅啟 **1 個 ARM64 原生 `pgvector:pg16` 容器**（`~2GB RAM`），`agent-api` 與同步腳本跑在本機 Python `venv`，`redis` 與 `langfuse` 放在 Docker Compose `--profile full` / `--profile observability` 選配開啟。
- **未來升正式 MVP**：直接於 `8C / 32GB / 250GB NVMe` 啟用 `--profile full`（加入 Redis 與 Langfuse），**程式碼無需重寫**。

```mermaid
flowchart LR
    Client["使用者（Google SSO / Dev Header）"] --> AUTH["Auth & Principal Resolver<br/>Google OIDC + Google Groups (情況 A)"]
    AUTH -->|"注入 allowed_principals"| API["agent-api (FastAPI + LangGraph)"]
    API -->|"Hybrid Search + allowed_principals 硬過濾"| PG["postgres:16 + pgvector (ARM64)"]
    API -->|"Small Model (Router/Grader)<br/>Large Model (Synthesizer)<br/>Embedding API"| CLOUD["Cloud LLM API<br/>(可一鍵切本機 Ollama / Mock)"]
    API -->|"即時回查最新版本 / 整頁 SOP（只讀 + TTL 快取）"| CONF["Confluence<br/>(Cloud + Google Sync / DC)"]
    CONF -->|"增量同步 (CQL + Space Allowlist + ACL)<br/>HTML→Markdown + 去敏"| ING["ingest_to_pgvector.py"]
    ING -->|"Upsert Chunks + allowed_principals"| PG
```

| 服務 | Image / 實作 | PoC 預設 | 說明 |
|---|---|---|---|
| `postgres` | `pgvector/pgvector:pg16`（支援 `linux/arm64`） | **預設啟動** | 儲存 chunks、DB 摘要、Confluence 頁面、`allowed_principals`、HNSW 與全文索引 |
| `agent-api` | Python FastAPI + LangGraph（本機 `venv` 或容器） | **本機直跑** | 提供 `/api/v1/query`、`/api/v1/sync/confluence`、`/api/v1/health` |
| `redis` | `redis:7-alpine` | 選配 `--profile full` | PoC 先以本機記憶體 `TTLCache` 替代，正式版再切 Redis |
| `langfuse` | Docker Compose `--profile observability` | 選配 | PoC 先透過 `agent_trace` JSON 觀察，正式版再啟 Langfuse |

---

## 3. PostgreSQL (`pgvector`) 資料表與混合檢索設計

為支援 **文件知識（`docs`）**、**維運事件（`ops_events`）** 與 **DB 摘要/證據（`db_operations`）** 統一治理與高效過濾，設計兩張核心表：

### 3.1 `rag_chunks`（主檢索表）
- `chunk_id TEXT PRIMARY KEY`
- `doc_id TEXT NOT NULL`
- `index_namespace TEXT NOT NULL`（`docs` | `confluence_docs` | `ops_events` | `db_operations`）
- `project TEXT NOT NULL`（例：`06-DevTools`、`08-Database/DB-Automation`、`confluence:<SPACE_KEY>`）
- `module TEXT NOT NULL`（例：`migration`、`backup-recovery`、`monitoring`、`control-plane` 或 Confluence Space / Parent Section）
- `source_type TEXT NOT NULL`（`runbook` | `architecture` | `confluence_page` | `summary` | `evidence` | `checklist`）
- `sensitivity TEXT NOT NULL DEFAULT 'internal'`（`public` | `internal` | `restricted`）
- `allowed_principals TEXT[] NOT NULL DEFAULT ARRAY['public']::text[]`（**情況 A：Google Workspace By-User ACL**，存 `public`、`group:<google_group_or_confluence_group>`、`user:<email>`、`space:<SPACE_KEY>`）
- `source_path TEXT NOT NULL`（Repo 相對路徑或 Confluence Page URL）
- `content TEXT NOT NULL`（Confluence chunk 自動帶入麵包屑前綴 `[Space > Parent > Page > Heading]`）
- `metadata JSONB NOT NULL DEFAULT '{}'::jsonb`（含 `tags`、`labels`、`owner`、`space_key`、`page_id`、`page_version`、`breadcrumb`、`schema_file`、`action_scope`、`updated_at`）
- `embedding vector(1536)`（維度由環境變數 `EMBEDDING_DIM` 對齊，預設 1536）
- `tsv tsvector GENERATED ALWAYS AS (to_tsvector('simple', coalesce(doc_id,'') || ' ' || coalesce(module,'') || ' ' || content)) STORED`
- `updated_at TIMESTAMPTZ NOT NULL DEFAULT now()`

### 3.1b `rag_sync_state`（增量同步水位表）
- `source_name TEXT PRIMARY KEY`（例：`confluence:SRE`、`confluence:DBA`）
- `last_synced_at TIMESTAMPTZ`
- `last_cursor TEXT`
- `synced_doc_count INTEGER NOT NULL DEFAULT 0`
- `metadata JSONB NOT NULL DEFAULT '{}'::jsonb`
- `updated_at TIMESTAMPTZ NOT NULL DEFAULT now()`

### 3.2 索引策略
- **向量索引**：`USING hnsw (embedding vector_cosine_ops)`（10 萬筆以下查詢 < 20ms）
- **全文索引**：`USING gin (tsv)` + `pg_trgm`（兼顧中英文關鍵字、錯誤碼、檔名精準匹配）
- **治理過濾索引**：`BTREE (index_namespace, sensitivity, project, module)` + **`GIN (allowed_principals)`**（支援毫秒級 By-User 陣列交集 `allowed_principals && :user_principals`）

### 3.3 混合檢索融合（RRF — Reciprocal Rank Fusion）
每次檢索先強制套用 **`allowed_principals && :user_principals`** 與 `sensitivity = ANY(:allowed_sensitivities)` 硬過濾（由 Auth / Guardrail 層決定，LLM 不可繞過），再分別取：
1. Vector Cosine Top-20（語意召回）
2. Keyword / Trigram Top-20（精準關鍵字召回）
3. 以 `RRF_score = 1 / (60 + rank_vec) + 1 / (60 + rank_kw)` 融合，取 Top-K（預設 `K = 6`）並可選套用輕量 Rerank。

### 3.4 Confluence 知識同步與安全治理規格
- **雙環境相容**：透過 `CONFLUENCE_DEPLOYMENT_TYPE=cloud|datacenter` 切換認證（Cloud：Email + API Token；Data Center：PAT Bearer Token），並內建 `mock` 模式支援離線測試。
- **Space Allowlist 與 Label 密級映射**：僅同步 `CONFLUENCE_ALLOWED_SPACES` 白名單內的 Space（例：`SRE,DBA,ARCH`）；命中排除標籤（例：`do-not-index`, `draft`, `secret`）直接跳過；命中 `restricted` 標籤則標記 `sensitivity='restricted'`。
- **結構保留轉換（Storage XHTML → Markdown）**：保留標題階層（`h1`~`h4`）、表格（Markdown Table）、程式碼區塊與常見 Macro（Code / Info / Warning / Expand），再以 Heading-Aware 策略切分，並為每個 chunk 加上麵包屑 `Space > Parent > Page > Section`。
- **強制去敏與增量更新**：入庫前套用既有的 `sanitize_records` 去敏規則去除明顯 Token / Password / Key；依據 `rag_sync_state.last_synced_at` 與 `page_version` 只增量重算異動頁面，更新前先清除該 `page_id` 舊 chunks。

### 3.5 Google Workspace By-User 權限裁剪（情況 A）
- **架構假設**：公司 Confluence Cloud 已與 Google Workspace 同步帳號與群組（Atlassian Guard / SCIM）。
- **查詢端身分解析（`agentic/auth.py`）**：
  - `AUTH_MODE=google_oidc`：驗證前端傳入的 Google ID Token，取得 `email`，再透過 Google Cloud Identity / Directory API（或快取對照表）解析該使用者的 Google Groups，組出不可變的 `user_principals = ["public", f"user:{email}", "group:<g1>", ...]`。
  - `AUTH_MODE=dev_header`（PoC 開發模式）：由 HTTP Header `X-User-Email` + 本地 `dev_user_groups.example.json` 快速切換不同使用者身分驗證 By-User 隔離效果。
- **同步端 ACL 對齊**：同步 Confluence 頁面時，一併讀取 Space 群組權限與 Page Restrictions，轉換為標準化 `allowed_principals` 寫入 `rag_chunks`；後續可每 15~30 分鐘執行輕量 ACL-only 同步而不必重算 Embedding。

---

## 4. Retrieval Tools 契約（Agent 可呼叫工具集）

將傳統單一查詢拆分為 **4 個只讀工具**（強制綁定使用者 `allowed_sensitivities`，LLM 不可繞過）：

| Tool 名稱 | 適用情境 | 關鍵參數 | 回傳內容 |
|---|---|---|---|
| `search_docs` | 查 Repo 與 Confluence 的 SOP、Runbook、架構規格、Checklist | `query`, `namespace?` (`docs`/`confluence_docs`/all), `module?`, `space_key?`, `top_k=5` | 含 `chunk_id`, `doc_id`, `source_path`（含 Confluence URL）, `breadcrumb`, `score`, `content` 的清單 |
| `search_db_summaries` | 查 DB 備份、遷移、監控、Ansible 摘要與風險紀錄 | `query`, `module?`, `include_evidence=False`, `top_k=5` | 摘要紀錄、`severity`/`risk_level`、`recommended_checks`、`source_path` |
| `fetch_evidence_detail` | 針對已找到的 `doc_id` 或 `chunk_id` 回查完整上下文與關聯證據 | `doc_id` 或 `chunk_id` | 該文件相鄰 chunks 或對應 `record_type='evidence'` 完整細節 |
| `fetch_confluence_page` | 即時回查 Confluence 最新頁面全文（Parent-Document / 確認 SOP 是否剛改版，帶 Redis 5 分鐘快取） | `page_id` 或 `title` + `space_key?` | 最新版 Markdown 內容、`version`、`last_updated`、`page_url`（受 Space Allowlist 與密級保護） |

---

## 5. LangGraph 6 節點狀態機設計

### 5.1 狀態結構（`AgentState`）

```python
class AgentState(TypedDict):
    # 輸入與安全上下文（由系統注入，不允許 LLM 竄改）
    query: str
    allowed_sensitivities: list[str]
    project_filter: str | None
    module_filter: str | None

    # 規劃與路由
    intent: str                      # runbook_qa | incident_triage | evidence_review | direct_answer
    sub_queries: list[dict]          # [{"tool": "search_docs", "query": "...", "module": "..."}]
    attempted_queries: list[str]     # 去重紀錄，防止死循環

    # 證據收集與自檢
    retrieved_chunks: list[dict]     # 累積去重後的證據
    graded_chunks: list[dict]        # 通過相關性評分的證據
    evidence_sufficient: bool
    missing_aspects: str             # Grader 指出的缺漏面向，供 Rewrite 使用
    retry_count: int                 # 上限 max_retries = 2
    tool_call_count: int             # 上限 max_tool_calls = 6

    # 輸出與追蹤
    final_response: dict             # 相容 Control Plane Output Contract
    trace_events: list[dict]         # 每一步節點耗時、決策與模型層級
```

### 5.2 狀態轉移圖

```mermaid
flowchart TD
    START([Start]) --> G["1. guardrail_node<br/>權限過濾注入 + 輸入校驗 + 預算初始化"]
    G --> R["2. router_planner_node (Small Model)<br/>意圖分類 + 決定工具與 1~3 個子查詢"]

    R -->|"intent == direct_answer"| S
    R -->|"需要檢索"| T["3. retrieve_tools_node<br/>呼叫 search_docs / search_db_summaries / fetch_evidence_detail<br/>並寫入 attempted_queries"]

    T --> GR["4. grade_evidence_node (Small Model)<br/>逐條篩選相關證據 + 判斷是否足夠"]

    GR -->|"不足 且 retry_count < 2"| RW["4b. rewrite_query_node (Small Model)<br/>依 missing_aspects 改寫查詢或擴大過濾"]
    RW --> T

    GR -->|"證據足夠"| S["5. synthesize_node (Large Model)<br/>依 Output Contract 產出結論 + 強制 Citation"]
    GR -->|"不足 且已達重試上限"| FB["6. fallback_node<br/>誠實回報證據不足 + 建議人工查核 SOP"]

    S --> END([End])
    FB --> END
```

### 5.3 大小模型分層路由（Cloud LLM API）

透過環境變數集中配置，支援任何 OpenAI-compatible 介面（OpenAI / Azure / LiteLLM / OpenRouter / Gemini OpenAI endpoint）：

- `LLM_PROVIDER`：`openai_compatible` | `mock`（無金鑰時自動支援本地確定性 Mock，供 CI 與離線驗證）
- `LLM_SMALL_MODEL`：用於 `router_planner`、`grade_evidence`、`rewrite_query`（例：`gpt-4o-mini` / `gemini-2.5-flash`）
- `LLM_LARGE_MODEL`：用於 `synthesize`（例：`gpt-4o` / `gemini-2.5-pro`）
- `EMBEDDING_MODEL`：例：`text-embedding-3-small`（1536 維）

### 5.4 強制輸出契約（相容既有 Control Plane Spec）

```json
{
  "summary": "依據 DB Migration Runbook 與最近一次 precheck 證據...",
  "possible_causes": ["..."],
  "recommended_checks": ["..."],
  "related_artifacts": ["08-Database/DB-Automation/migration/README.md"],
  "citations": [
    {
      "chunk_id": "db-migration-readme#0",
      "doc_id": "db-migration-readme",
      "source_path": "08-Database/DB-Automation/migration/README.md",
      "relevance_reason": "定義 precheck 失敗時的回滾與停機閘門"
    }
  ],
  "confidence": "high",
  "recommended_policy": "hold",
  "fallback_triggered": false,
  "agent_trace": {
    "intent": "runbook_qa",
    "retries": 0,
    "tool_calls": 2,
    "latency_ms": 1850
  }
}
```

---

## 6. 目標目錄結構（無破壞性擴充既有 `ai-rag/`）

保留既有 Phase 6 根目錄腳本不動，新增 `agentic/` 子目錄與基礎設施檔：

```text
06-DevTools/automation/ai-rag/
├── AI-RAG-ARCHITECTURE.md              # (既有) Phase 6 基礎架構
├── AGENTIC-RAG-TIER1-SPEC.md           # (本文件) Phase 7 檔位 1 規格書
├── docker-compose.yml                  # (7-02) pgvector + redis + agent-api (+ 可選 langfuse)
├── .env.example                        # (7-02) Cloud LLM API / PG / Redis 設定範本
├── sql/
│   └── 001_init_pgvector.sql           # (7-02) pgvector + tsvector + HNSW/GIN Schema
└── agentic/
    ├── requirements.txt                # (7-02) langgraph, fastapi, psycopg, pgvector, redis, openai
    ├── config.py                       # (7-02) 環境變數、大小模型路由與護欄上限
    ├── db.py                           # (7-02) PostgreSQL 連線、sync_state 與 Hybrid Search (RRF) 查詢
    ├── confluence_connector.py         # (7-02) Confluence (Cloud/DC/Mock) 增量同步、HTML→Markdown、Space Allowlist 與即時頁回查
    ├── ingest_to_pgvector.py           # (7-02) 串接 Repo docs / DB summaries / Confluence 寫入 pgvector
    ├── llm_client.py                   # (7-03) Cloud LLM / Embedding 抽象層 + Mock 模式
    ├── tools.py                        # (7-03) search_docs / search_db_summaries / fetch_evidence_detail / fetch_confluence_page
    ├── graph.py                        # (7-03) LangGraph 6 節點狀態機
    ├── api.py                          # (7-04) FastAPI 服務（/api/v1/query, /api/v1/sync/confluence, /api/v1/health）與 Redis Cache
    └── eval_runner.py                  # (7-05) Golden Eval Set 評測器（Recall / Citation / Fallback / 延遲）
```

---

## 7. Phase 7 分步執行計畫與驗收門檻

| Step | 任務 | 核心產出 | 驗證方式 |
|---|---|---|---|
| **7-01** | 規格與 Roadmap 定調（含 Confluence 整合） | `AGENTIC-RAG-TIER1-SPEC.md`、`ROADMAP.md`、`STATE.md` | 文件完整涵蓋架構、Schema、Confluence 增量同步與安全邊界、狀態機與分步計畫 |
| **7-02** | 基礎設施、Confluence 連接器與 Hybrid 向量寫入 | `docker-compose.yml`、`.env.example`、`001_init_pgvector.sql`、`db.py`、`confluence_connector.py`、`ingest_to_pgvector.py` | SQL / Compose 語法驗證通過；Mock Confluence HTML→Markdown 切分、去敏、增量同步與 `pgvector` payload 驗證通過 |
| **7-03** | Retrieval Tools（含 Confluence 即時回查）與 LangGraph 狀態機 | `llm_client.py`、`tools.py`、`graph.py` | 通過單元測試與 Mock E2E（涵蓋單跳、Confluence 最新頁回查、重寫閉環、上限觸發 Fallback、Sensitivity 過濾） |
| **7-04** | FastAPI 服務與 Control Plane 整合 | `api.py`（含 `/api/v1/sync/confluence` 手動/Webhook 增量觸發） | `/api/v1/health` 與 `/api/v1/query` 回傳符合 `Output Contract` 與 `citations`（含 Confluence URL） |
| **7-05** | Golden Eval Set 與評測回歸 | 擴充評測題庫（含 Confluence SOP 題、拒答題、多跳題）+ `eval_runner.py` | 產出基準報告：Recall@5、Citation 覆蓋率、不可回答題正確 Fallback 率 |
