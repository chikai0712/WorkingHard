# Agentic RAG × Confluence 搭建與實作步驟指南（MacBook M3 24GB PoC 版）

> 本指南彙整如何將傳統 RAG 升級為 **Agentic RAG（LangGraph + PostgreSQL `pgvector` + Cloud LLM API + Confluence + Google Workspace By-User ACL）**，並以 **MacBook M3 24GB 單機 PoC** 作為最快落地環境，未來可無縫水平擴展至正式生產環境。

---

## 1. 整體架構圖（M3 24GB PoC 單機極簡版）

```mermaid
flowchart TB
    subgraph MAC["MacBook M3 (24GB Unified Memory)"]
        subgraph OFFLINE["① 離線增量同步流（Python CLI 手動 / 排程）"]
            C1["Confluence API<br/>(白名單 1~2 個 Space)"] --> PARSE["HTML → Markdown<br/>保留表格 / Code / 麵包屑"]
            REPO["既有 Repo 文件 + DB 摘要（選配）"] --> SAN["去敏 + Metadata 校驗<br/>+ Heading 切分 + ACL 計算"]
            PARSE --> SAN
            SAN --> EMB["Cloud Embedding API<br/>(或本機 Ollama bge-m3)"]
        end

        subgraph DOCKER["Docker 容器（唯一常駐，~1.5~2GB RAM）"]
            PG["PostgreSQL 16 + pgvector (ARM64 原生)<br/>• rag_chunks (向量 HNSW + 全文 GIN + allowed_principals GIN)<br/>• rag_sync_state (增量水位)"]
        end

        EMB -->|"Upsert 新版 / 清除舊版"| PG

        subgraph ONLINE["② 線上 Agentic 問答流（Mac 本機 FastAPI + LangGraph）"]
            U["使用者（Google SSO / Dev Header）"] --> AUTH["Principal Resolver (情況 A)<br/>Google OIDC + Google Groups"]
            AUTH --> N1["1. Guardrail Node<br/>硬注入 allowed_principals / sensitivity<br/>設定 max_retries = 2, max_tool_calls = 6"]
            N1 --> N2["2. Router & Planner（小模型）<br/>判斷直答 / 單查 / 拆解 2~3 個子查詢"]
            N2 --> N3["3. Retrieval Tools（4 個只讀工具）<br/>• search_docs (pgvector Hybrid RRF)<br/>• search_db_summaries<br/>• fetch_evidence_detail<br/>• fetch_confluence_page (即時抓最新頁 + TTL 快取)"]
            N3 <-->|"Hybrid Search + ACL 硬過濾"| PG
            N3 <-->|"即時回查最新整頁 SOP"| C1
            N3 --> N4["4. Grader 自檢（小模型）<br/>判斷證據是否相關且足夠"]
            N4 -->|"不足且重試 < 2"| N4B["Query Rewrite（小模型）<br/>依缺漏改寫關鍵字並防重複"]
            N4B --> N3
            N4 -->|"證據足夠"| N5["5. Synthesizer（大模型）<br/>結構化建議 + 強制 Confluence URL 引用 + 信心度"]
            N4 -->|"重試超限 / 查無依據"| N6["6. Fallback 兜底<br/>誠實拒答 + 建議人工 SOP"]
            N5 & N6 --> OUT["輸出相容 Control Plane Output Contract + agent_trace"]
        end
    end
```

---

## 2. 機器規格與擴展檔位對照

| 檔位 | 適用規模 | 機器數量與建議規格 | 備註 |
|---|---|---|---|
| **PoC（目前目標）** | 1~2 個 Confluence Space（500~2,000 頁）、5~10 人測試 | **本機 MacBook M3 24GB**（或 1 台 `4C / 16GB / 100GB SSD` 雲端 VM，**免 GPU**） | 只起 1 個 `pgvector` 容器，省掉 Redis / Langfuse，整套耗不到 3GB RAM |
| **檔位 1：正式 MVP** | 10~50 人、< 5 QPS、< 10 萬 chunks | 1 台 CPU 機：`8C / 32GB / 250~300GB NVMe`（**免 GPU**） | 開啟 `docker compose --profile full` 加入 Redis + Langfuse |
| **檔位 2：部門 HA 生產** | 100~1,000 人、5~20 QPS、10 萬~200 萬 chunks | 5 台 CPU 機（2 編排 + 2 資料主從 + 1 入庫/監控）+ 選配 1 張 `L4 24G` 或 2 台 GPU | 大小模型分層（Router/Grader 佔 ~70% 呼叫用小模型，省 60%+ 成本） |

> **M3 24GB 額外紅利**：本系統採用 OpenAI-compatible 介面，若 PoC 想測「資料不出本機」或省 Embedding 費用，只要改 `.env` 指向本機 **Ollama**（Metal GPU 跑 `bge-m3` + `qwen2.5:7b`），**程式碼一行不用改**。

---

## 3. 前置準備：Confluence 與 Google 權限設定

### 3.1 Confluence Cloud 只讀權限（最小權限原則）
- **不需要 Admin 權限**：帳號只需目標白名單 Space（如 `SRE`、`DBA`）的 **`View`（檢視）** 權限。
- 前往 `https://id.atlassian.com/manage-profile/security/api-tokens` 建立 **Scoped API Token**，僅勾選以下只讀 Scopes：
  - `read:page:confluence`
  - `read:space:confluence`
  - `read:label:confluence`
  - `search:confluence`
- **禁止勾選任何 `write:*` 或 `delete:*`**。
- 拿到 Token 後，用一行 `curl` 驗證權限是否到位（回傳 `200 OK` 與 `results` 即成功）：
  ```bash
  curl -s -u "你的Email:你的API_TOKEN" \
    -H "Accept: application/json" \
    "https://<你的網域>.atlassian.net/wiki/rest/api/content/search?cql=space=%22<SPACE_KEY>%22+AND+type=page&limit=3"
  ```
- *(若為地端 Confluence Data Center，改用個人檔案內建立的 Personal Access Token `PAT`，並於 `.env` 設 `CONFLUENCE_DEPLOYMENT_TYPE=datacenter`。)*

### 3.2 Google Workspace By-User 權限裁剪（情況 A）與權限繼承原則
當 Confluence Cloud 與 Google Workspace 同步群組（Atlassian Guard / SCIM）時：
- **查詢端身分**：使用者透過 Google OIDC 登入取得驗證過的 `email`，後端解析出 `allowed_principals = ["public", "user:<email>", "group:<g1>", ...]`，由 `guardrail_node` 硬性注入 SQL 條件：
  ```sql
  WHERE allowed_principals && :user_principals::text[]
    AND sensitivity = ANY(:allowed_sensitivities::text[])
  ```
- **Google 巢狀群組繼承**：正式對接 Google Groups API 時，應使用 Cloud Identity `searchTransitiveGroups`（或遞迴群組展開）以展開子群組 → 父群組繼承關係。
- **Confluence 父子頁權限繼承**：Confluence 的 View Restriction 會從父頁繼承至子頁，正式同步應將 `Space 權限 ∩ ancestors 限制 ∩ 本頁限制` 取交集算為有效 ACL 存入 `allowed_principals`。
- **系統邊界**：Google OAuth Token 不可直接呼叫 Confluence API；由後端只讀 Service Account 同步與即時讀頁，並以該使用者的 `allowed_principals` 強制把關。
- **PoC 快速開發模式**：先設 `AUTH_MODE=dev_header`，透過 `X-User-Email` + `agentic/dev_user_groups.example.json` 即可秒測不同 Google 群組身分的權限隔離；正式版改 `AUTH_MODE=google_oidc` 即可無痛切換。

---

## 4. M3 MacBook 單機搭建步驟（Step-by-Step）

> **完全不用手動把 Confluence 文件複製到本地資料夾！** Confluence 頁面直接透過 API 增量同步進 `pgvector`。

### Step 1：準備設定檔
```bash
cd 06-DevTools/automation/ai-rag
cp .env.example .env
```
編輯 `.env`：
- **先跑離線 Mock 測試**：維持預設 `CONFLUENCE_DEPLOYMENT_TYPE=mock`、`EMBEDDING_PROVIDER=mock`、`LLM_PROVIDER=mock` 即可直接跑。
- **接真實 Confluence + Cloud LLM**：填入 `CONFLUENCE_BASE_URL`、`CONFLUENCE_USER_EMAIL`、`CONFLUENCE_API_TOKEN`、`CONFLUENCE_ALLOWED_SPACES`、`LLM_API_KEY`、`EMBEDDING_API_KEY` 並將 provider 改為 `cloud` / `openai_compatible`。

### Step 2：啟動單機 PostgreSQL (`pgvector`) 容器
建議在 M3 MacBook 安裝 **OrbStack**（或 Docker Desktop 配 4~6GB RAM）：
```bash
docker compose up -d
```
容器啟動時會自動執行 `sql/001_init_pgvector.sql`，建立：
- `rag_chunks`（含 `vector(1536)` HNSW、`tsvector`/`pg_trgm` 全文與 `allowed_principals` GIN 索引）
- `rag_sync_state`（增量同步水位表）

*(未來要開 Redis，再執行 `docker compose --profile full up -d`。)*

### Step 3：建立 Python 虛擬環境並安裝依賴
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r agentic/requirements.txt
```

### Step 4：驗證模組與離線 Mock 權限隔離測試（免 Docker 也能先跑）
```bash
# 1. 跑 Phase 7-02 驗收單元測試（HTML→Markdown 表格/Code、去敏、Space 白名單、By-User ACL 隔離）
python3 agentic/test_phase7_02.py

# 2. 跑無資料庫乾跑（確認入庫切分與統計）
python3 agentic/ingest_to_pgvector.py --dry-run --full-sync
```

### Step 5：正式同步 Confluence 進入 `pgvector`
```bash
# 首次全量同步白名單 Confluence Space（建議加 caffeinate -i 避免 Mac 合蓋休眠）
caffeinate -i python3 agentic/ingest_to_pgvector.py --source confluence --full-sync

# 後續日常增量同步（自動讀取 rag_sync_state 水位，只重算異動頁面）
python3 agentic/ingest_to_pgvector.py --source confluence
```
若同時要納入 Repo 文件與 DB-Automation 摘要，可先跑 `python3 run_local_rag_pipeline.py` 再執行 `--source all`。

---

## 5. Phase 6 → Phase 7 升級對照與實作進度

| 階段 | 項目 | 核心交付檔案 | 狀態 |
|---|---|---|---|
| **Phase 6** | 本地 RAG Foundation（JSON Pipeline + Control Plane Output Contract） | `run_local_rag_pipeline.py`、`ingest_documents.py`、`sanitize_records.py`、`query_local_rag.py` | ✅ 完成 |
| **Phase 7-01** | Tier 1 / PoC 規格書、Confluence 與 Google 情況 A 權限設計 | `AGENTIC-RAG-TIER1-SPEC.md`、`AGENTIC-RAG-POC-SETUP-GUIDE.md` | ✅ 完成 |
| **Phase 7-02** | 單機 `pgvector` Compose、Schema、Google By-User ACL、Confluence 連接器與 Hybrid 入庫 | `docker-compose.yml`、`.env.example`、`sql/001_init_pgvector.sql`、`agentic/{config,auth,db,confluence_connector,ingest_to_pgvector,test_phase7_02}.py` | ✅ 完成（5/5 測試通過） |
| **Phase 7-03** | 大小模型路由、4 個 Retrieval Tools（含即時查 Confluence）與 LangGraph 6 節點狀態機 | `agentic/{llm_client,tools,graph}.py` | ⏳ 下一步 |
| **Phase 7-04** | FastAPI 服務與 Control Plane Output Contract 對接（含 `/api/v1/sync/confluence`） | `agentic/api.py` | 🔲 待執行 |
| **Phase 7-05** | Golden Eval Set（Confluence 表格題、模糊改寫題、庫外拒答題）與評測回歸 | `agentic/eval_runner.py` | 🔲 待執行 |

---

## 6. PoC 最終 4 大驗收場景（Phase 7-03 ~ 7-05 完成後）

1. **Confluence SOP 表格與步驟精準問答**：保留表格結構，輸出可直接點擊的 **Confluence Page URL Citation**。
2. **模糊提問自動糾偏（Self-Correction）**：透過 `agent_trace` 驗證 Grader 發現證據不足 → 自動 Query Rewrite 重查 → 給出正確答案。
3. **即時回查最新頁面**：透過 `fetch_confluence_page` 拉回整頁最新 SOP，避免切片殘缺或過期。
4. **權限隔離與誠實拒答**：不同 Google 群組身份看不到越權頁面；知識庫沒有的問題觸發 `fallback` 誠實拒答（零幻覺）。

詳細技術契約與資料表設計請參閱 [AGENTIC-RAG-TIER1-SPEC.md](./AGENTIC-RAG-TIER1-SPEC.md)。
