# DevTools — Roadmap

## Overview

建立可重用的開發工具與平台自動化 skeleton，先以規格化目錄與樣板腳本為主，不接真實環境。

### Phase 0：Planning 初始化
**Goal**: 建立 `06-DevTools` 子專案 planning 文件。

- [x] 建立 `.planning/CONTEXT.md`
  - 驗證方式：檔案存在且包含任務規格、限制與 Forbidden Zones。
  - 相關路徑：`06-DevTools/.planning/CONTEXT.md`
- [x] 建立 `.planning/ROADMAP.md`
  - 驗證方式：存在 phases、驗證方式與進度表。
  - 相關路徑：`06-DevTools/.planning/ROADMAP.md`
- [x] 建立 `.planning/STATE.md`
  - 驗證方式：記錄當前任務、User Story、Acceptance Criteria 與下一步。
  - 相關路徑：`06-DevTools/.planning/STATE.md`

### Phase 1：共用 automation skeleton
**Goal**: 建立 FinOps / Reporting / Shared utilities 骨架。

- [x] 建立 `automation/shared/`
  - 驗證方式：存在共用 shell / Python helper skeleton 與 `.env.example`。
  - 相關路徑：`06-DevTools/automation/shared/`
- [x] 建立 `automation/finops/`
  - 驗證方式：存在成本盤點、閒置資源報表 skeleton 與 README。
  - 相關路徑：`06-DevTools/automation/finops/`
- [x] 建立 `automation/reporting/`
  - 驗證方式：存在 log / metrics / dashboard / reporting skeleton 與 README。
  - 相關路徑：`06-DevTools/automation/reporting/`

### Phase 2：FinOps + Reporting 實戰版 skeleton 🔄
**Goal**: 讓 `automation/finops/` 與 `automation/reporting/` 從初版 skeleton 提升到可套用模板層級。

- [x] 建立成本報表 / 預算門檻 / 標籤稽核模板
  - 驗證方式：存在 FinOps config、budget thresholds、tag audit 或對應範本。
  - 相關路徑：`06-DevTools/automation/finops/`
- [x] 建立 incident / metrics / dashboard reporting 模板
  - 驗證方式：存在 incident summary、metric snapshot、dashboard metadata 或對應範本。
  - 相關路徑：`06-DevTools/automation/reporting/`
- [x] 更新 Python skeleton 與 README
  - 驗證方式：`idle_resource_report.py` 與 `generate_summary.py` 可輸出新模板資訊，且 Python 語法檢查通過。
  - 相關路徑：`06-DevTools/automation/finops/`、`reporting/`

### Phase 3：防禦工具整合到 Git 工作流 🔄
**Goal**: 以防禦導向方式整合 repo-level security scanning。

- [x] 建立 GitHub Actions 掃描 workflow
  - 驗證方式：存在 workflow，包含 secret scanning、SAST、vulnerability scan 階段。
  - 相關路徑：`.github/workflows/`
- [x] 建立 gitleaks / semgrep / trivy 設定檔
  - 驗證方式：存在對應設定檔與基本規則/排除說明。
  - 相關路徑：repo root、`06-DevTools/automation/`
- [x] 補使用說明與 guardrails
  - 驗證方式：存在 README 或總覽文件說明如何在防禦情境下使用。
  - 相關路徑：`06-DevTools/automation/`

### Phase 4：Cross-Project Health / Source / Security Gates 🔄
**Goal**: 建立跨專案共用的健康檢測、源碼檢測與資安 gate 模型。

- [x] 建立 shared gate framework 與 decision model
  - 驗證方式：存在共用 framework 文件，說明 health/source/security gate 的事件、輸入、輸出與 block/hold/rollback 模型。
  - 相關路徑：`06-DevTools/automation/`
- [x] 建立 health / source / security gate 範本
  - 驗證方式：存在 YAML/JSON/example config，描述檢測項目、門檻、事件與後續決策。
  - 相關路徑：`06-DevTools/automation/`
- [x] 讓 `02` 與 `08` 文件引用 shared gate model
  - 驗證方式：`02-Cloud-Deploy` 與 `08-Database/DB-Automation` 至少有總覽或 README 引用 shared gate framework。
  - 相關路徑：`02-Cloud-Deploy/automation/`、`08-Database/DB-Automation/`

### Phase 5：Unified Automation Management UI 🔄
**Goal**: 建立跨專案統一管理介面第一版。

- [x] 建立 Web UI skeleton 與 module dashboard
  - 驗證方式：存在前端頁面，可顯示模組總覽、gate 狀態與模組細節卡片。
  - 相關路徑：`06-DevTools/automation/control-plane/`
- [x] 建立 mock actions 與 local data model
  - 驗證方式：存在本地 data source 與基本操作按鈕，可顯示 mock action result。
  - 相關路徑：`06-DevTools/automation/control-plane/`
- [x] 補使用說明與架構定位
  - 驗證方式：存在 README 或說明文件，描述 UI 範圍、限制與後續真實接線方向。
  - 相關路徑：`06-DevTools/automation/control-plane/`
- [x] 將 module state 抽成 JSON data source
  - 驗證方式：存在獨立 JSON data source，前端可讀取並渲染；失敗時有 fallback 行為。
  - 相關路徑：`06-DevTools/automation/control-plane/`
- [x] 接上本地 dry-run adapters
  - 驗證方式：存在受控本地 adapter，可針對既有 skeleton 執行 dry-run 命令並回傳結果；UI 可顯示真實本地 dry-run output。
  - 相關路徑：`06-DevTools/automation/control-plane/`

### Phase 6：AI Analysis Architecture + RAG Foundation 🔄
**Goal**: 建立跨 `06-DevTools` 與 `08-Database/DB-Automation` 的 AI 分析與 RAG 骨架規格。

- [x] 建立平台級 AI / RAG 架構文件
  - 驗證方式：存在 architecture 文件，定義 data sources、ingestion、metadata、retrieval、orchestration、governance 與導入 phases。
  - 相關路徑：`06-DevTools/automation/`
- [x] 建立 RAG dataset / ingestion skeleton
  - 驗證方式：存在 example config、dataset source、metadata schema 或對應 skeleton。
  - 相關路徑：`06-DevTools/automation/`
- [x] 建立 DB 專屬 AI / RAG 導入文件與來源清單
  - 驗證方式：存在 DB 專屬文件，說明 migration / backup / monitoring / remediation / ansible 的可導入資料與安全邊界。
  - 相關路徑：`08-Database/DB-Automation/`
- [x] 建立 ingestion script skeleton、evaluation examples 與 control-plane AI recommendation 規格
  - 驗證方式：存在 ingestion script / chunking policy / evaluation questions、DB summary schema，以及 control-plane AI recommendation API / UI 規格文件。
  - 相關路徑：`06-DevTools/automation/ai-rag/`、`06-DevTools/automation/control-plane/`、`08-Database/DB-Automation/ai-rag/`

### Phase 7：Tier 1 Agentic RAG 升級（LangGraph + pgvector + Redis + Cloud LLM API + Confluence）🔄
**Goal**: 將現有本地 RAG Foundation 升級為單機可運作的檔位 1 Agentic RAG（1 台 CPU 機 + 雲端大小模型分層路由），整合 `08-Database/DB-Automation` 與 **Confluence（Cloud / Data Center 雙相容）** 知識源並保持 Recommendation-Only 治理邊界。

- [x] 7-01：建立 Tier 1 Agentic RAG 落地規格書與 Phase 7 路線圖（含 Confluence 增量同步與即時只讀 Tool 規格）
  - 驗證方式：存在 `AGENTIC-RAG-TIER1-SPEC.md`，明確定義單機 Docker Compose 配置、`pgvector` Hybrid Search + `rag_sync_state` Schema、Confluence HTML→Markdown 與 Space Allowlist、4 個 Retrieval Tools、LangGraph 6 節點狀態機、大小模型路由與 Output Contract。
  - 相關路徑：`06-DevTools/automation/ai-rag/AGENTIC-RAG-TIER1-SPEC.md`、`06-DevTools/.planning/ROADMAP.md`
- [x] 7-02：建置單機基礎設施（Docker Compose + `pgvector` Schema + Redis 選配）、Google By-User ACL 解析器（情況 A）、Confluence 連接器與 Hybrid 入庫寫入器
  - 驗證方式：`docker-compose.yml`、`.env.example`、`sql/001_init_pgvector.sql`、`agentic/{config,auth,db,confluence_connector,ingest_to_pgvector,test_phase7_02}.py` 建立完成並通過 `test_phase7_02.py`（5/5 OK）與 `--dry-run` 同步驗證。
  - 相關路徑：`06-DevTools/automation/ai-rag/`
- [ ] 7-03：實作 4 個 Retrieval Tools（含 `fetch_confluence_page`）、權限繼承補強與 LangGraph 6 節點狀態機（含大小模型路由與 Mock 模式）
  - 驗證方式：`llm_client.py`、`tools.py`、`graph.py` 可在 Mock 模式下跑通「單跳回答 / Confluence 最新頁回查 / 證據不足重寫重檢 / 超限 Fallback / 敏感度與權限繼承過濾（Google 巢狀群組遞移展開 + Confluence `ancestors.restrictions.read` 父子頁交集）」測試。
  - 相關路徑：`06-DevTools/automation/ai-rag/agentic/`
- [ ] 7-04：建立 FastAPI 服務與 Redis Cache，對齊 Control Plane Output Contract（含 Confluence 同步觸發端點）
  - 驗證方式：`api.py` 提供 `/api/v1/health`、`/api/v1/query`、`/api/v1/sync/confluence`，輸出包含 `citations`（含 Confluence URL）、`confidence`、`recommended_policy` 與 `agent_trace`。
  - 相關路徑：`06-DevTools/automation/ai-rag/agentic/`
- [ ] 7-05：建立 Golden Eval Set 與評測腳本（含 Confluence SOP 題，傳統單跳 vs Agentic 閉環對比）
  - 驗證方式：`eval_runner.py` 可針對擴充題庫輸出 Recall、Citation 覆蓋率、Fallback 準確率與延遲摘要報告。
  - 相關路徑：`06-DevTools/automation/ai-rag/agentic/`、`06-DevTools/automation/ai-rag/evaluation-questions.example.json`

## Progress

| Phase | 完成 | 狀態 |
|-------|------|------|
| Phase 0 Planning 初始化 | 3/3 | ✅ Complete |
| Phase 1 共用 automation skeleton | 3/3 | ✅ Complete |
| Phase 2 FinOps + Reporting 實戰版 skeleton | 3/3 | ✅ Complete |
| Phase 3 防禦工具整合到 Git 工作流 | 3/3 | ✅ Complete |
| Phase 4 Cross-Project Health / Source / Security Gates | 3/3 | ✅ Complete |
| Phase 5 Unified Automation Management UI | 5/5 | ✅ Complete |
| Phase 6 AI Analysis Architecture + RAG Foundation | 4/4 | ✅ Complete |
| Phase 7 Tier 1 Agentic RAG 升級 | 2/5 | 🔄 In progress |
