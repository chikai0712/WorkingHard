# 多專案工作區 — 主狀態索引

> 這是工作區層級的索引檔案。
> **每個子專案有自己的 STATE.md**，請直接讀對應子專案的 planning 目錄。

## 恢復指令（按專案貼入）

```
# DNS/CDN Monitor
Read 01-DNS-Monitoring/.planning/STATE.md and ROADMAP.md, then tell me current progress.

# GlobalpingChecker
Read GlobalpingChecker/.planning/STATE.md and ROADMAP.md, then tell me current progress.

# Cloud Deploy
Read 02-Cloud-Deploy/.planning/STATE.md and ROADMAP.md, then tell me current progress.

# 台指期監控（Stock_Analize）
Read 03-Data-Analytics/Stock_Analize/.planning/STATE.md and ROADMAP.md, then tell me current progress.

# Cloudflare DNS data
Read 03-Data-Analytics/Cloudflare-DNS-data/.planning/STATE.md and ROADMAP.md, then tell me current progress.

# XE-Rate-Scraper
Read 03-Data-Analytics/XE-Rate-Scraper/.planning/STATE.md and ROADMAP.md, then tell me current progress.

# DB-Automation
Read 08-Database/DB-Automation/.planning/STATE.md and ROADMAP.md, then tell me current progress.

# Adaptive WAF Closed-Loop Defense Blueprint
Read 06-DevTools/adaptive-waf-closed-loop-defense/.planning/STATE.md and ROADMAP.md, then tell me current progress.

# 06-DevTools — Agentic RAG × Confluence PoC
Read 06-DevTools/.planning/STATE.md and ROADMAP.md, then tell me current progress.

# 10-AI-Platform（五大 AI 子專案）
Read 10-AI-Platform/01-ai-infrastructure/.planning/STATE.md and ROADMAP.md, then tell me current progress.
Read 10-AI-Platform/02-llm-planning/.planning/STATE.md and ROADMAP.md, then tell me current progress.
Read 10-AI-Platform/03-gpu-replanning/.planning/STATE.md and ROADMAP.md, then tell me current progress.
Read 10-AI-Platform/04-ai-gateway/.planning/STATE.md and ROADMAP.md, then tell me current progress.
Read 10-AI-Platform/05-token-accounting/.planning/STATE.md and ROADMAP.md, then tell me current progress.

# 11-Enterprise-Architecture-Templates（五大企業級服務範本）
Read 11-Enterprise-Architecture-Templates/.planning/STATE.md and ROADMAP.md, then tell me current progress.
```

## 子專案索引

| 專案 | 路徑 | 狀態 | 當前 Phase | 上次活動 |
|------|------|------|-----------|----------|
| **Enterprise Architecture Templates** | `11-Enterprise-Architecture-Templates/.planning/` | ✅ Complete | Phase 5 — 五大模組服務範本與自動驗證完成（待 PR 合併） | 2026-12-19 |
| **DevTools / Agentic RAG PoC** | `06-DevTools/.planning/` | 🔄 In progress | Phase 7 — Agentic RAG × Confluence PoC（7-01/7-02 完成，待 7-03） | 2026-12-09 |
| **AI Infrastructure** | `10-AI-Platform/01-ai-infrastructure/.planning/` | 🔲 新建立 | Phase 0 — 需求與架構定調 | 2026-12-03 |
| **LLM Planning** | `10-AI-Platform/02-llm-planning/.planning/` | 🔲 新建立 | Phase 0 — 需求與模型選型定調 | 2026-12-03 |
| **GPU Re-planning** | `10-AI-Platform/03-gpu-replanning/.planning/` | 🔲 新建立 | Phase 0 — 現況盤點與規劃目標 | 2026-12-03 |
| **AI Gateway** | `10-AI-Platform/04-ai-gateway/.planning/` | 🔲 新建立 | Phase 0 — 需求與閘道選型 | 2026-12-03 |
| **Token Accounting** | `10-AI-Platform/05-token-accounting/.planning/` | 🔲 新建立 | Phase 0 — 計量口徑與計費模型 | 2026-12-03 |
| **AI Video Studio** | `07-Personal/ai-video-studio/.planning/` | ✅ EP01 & Trailer Rendered | Phase 4 Complete — EP01 PHP2Shell + 頻道介紹預告片 1080p MP4 已修正音質並輸出 | 2026-12-02 |
| **Adaptive WAF Blueprint** | `06-DevTools/adaptive-waf-closed-loop-defense/.planning/` | ✅ M2 Complete | Milestone 3 — Policy Framework | 2026-08-01 |
| **RedSaaS** | `05-Services/RedSaaS/.planning/` | 🔲 新建立 | Phase 1 — 內部工具化 | 2026-07-09 |
| **DNS/CDN Monitor** | `01-DNS-Monitoring/.planning/` | 🔄 In progress | Phase 1 — 命名與範圍重整規格 | 2026-05-18 |
| **GlobalpingChecker V5** | `GlobalpingChecker/.planning/` | ⏸️ Paused | Phase 2 — 部署驗證 | 2026-03-19 |
| **Cloud Deploy** | `02-Cloud-Deploy/.planning/` | 🔄 In progress | Phase 4 — EC2 實機部署驗證 | 2026-05-07 |
| **Personal / Resume** | `07-Personal/Resume/` | ✅ Synced | Phase 33 — PennEngineering IT Manager, Taiwan Resume | 2026-09-23 |
| **台指期監控系統** | `03-Data-Analytics/Stock_Analize/.planning/` | 🔄 In progress | Phase A — A-06b Windows 實機測試 | 2026-03-26 |
| **Cloudflare DNS data** | `03-Data-Analytics/Cloudflare-DNS-data/.planning/` | 🔲 Pending | Phase 0 — 需求確認 | 2026-03-25 |
| **XE-Rate-Scraper** | `03-Data-Analytics/XE-Rate-Scraper/.planning/` | ✅ Stable | Phase 1 完成，Phase 2 選配 | 2026-03 |
| **DB-Automation** | `08-Database/DB-Automation/.planning/` | ⏸️ Paused | Phase 5 — DB AI Analysis + RAG Enablement | 2026-05-18 |

### [2026-12-19 20:51] — 建立 `11-Enterprise-Architecture-Templates/` 五大企業級服務範本套件並推送 PR 分支
- **Phase**: Phase 3 — 驗證與調整（03-08）
- **Status**: Complete（已推送至 `origin/feat/enterprise-service-templates`，待 PR 審核合併）
- **Done**: 透過獨立 `git worktree` 自 `main` 切出 `feat/enterprise-service-templates`，建立全量去識別化的五大服務範本模組（CTO 治理/FinOps、事件驅動資料中台、DevSecOps CI/CD 與供應鏈、資安治理與 MITRE ATT&CK v20、企業 AI 平台與現代 DDoS/Multi-CDN），搭配 `scripts/verify_all.py` 自動驗證跑了 116／共 116 全數通過；完全未觸動 `feat/ai-video-studio-pinned-topics-ep04` 工作區。
- **Next**: 於 GitHub 開啟 `feat/enterprise-service-templates` → `main` PR 審核並合併。
- **Blocker**: 無。

### [2026-12-08 20:22] — `06-DevTools` Phase 7-01/7-02 Agentic RAG × Confluence PoC 搭建指南與實作推送 GitHub
- **Phase**: Phase 3 — 驗證與調整（子專案進度同步）
- **Status**: Complete
- **Done**: 在 `06-DevTools/automation/ai-rag/` 完成 Phase 7-01/7-02（`AGENTIC-RAG-TIER1-SPEC.md`、`AGENTIC-RAG-POC-SETUP-GUIDE.md`、`docker-compose.yml`、`.env.example`、`sql/001_init_pgvector.sql`、`agentic/` 核心模組含 Google 情況 A By-User ACL、Confluence 連接器、Hybrid RRF 入庫與 `test_phase7_02.py` 5/5 通過），更新 README 與 planning 後推送至 `origin/main`。
- **Next**: 接續 `06-DevTools` Phase 7-03（LangGraph 6 節點狀態機與 4 個 Retrieval Tools）。
- **Blocker**: 無。

### [2026-12-03 09:47] — 產出網銀集團 CTO 視角《AI 平台整合架構與分階段落地藍圖》
- **Phase**: Phase 3 — 驗證與調整（03-07）
- **Status**: Complete
- **Done**: 依據網銀國際多份職缺交叉分析，產出完整 CTO 整合藍圖 `10-AI-Platform/CTO-AI-Platform-Master-Blueprint.md`（含 6 層企業架構 Mermaid 圖、端到端必經路徑治理 Sequence 圖、五大模組具體落地做法、L1/L2/L3 資料分級路由、地端 GPU 內部轉撥定價公式、跨部門 RACI 矩陣、30-60-90 天落地路線圖與經營層 KPI），並於 `10-AI-Platform/README.md` 與根目錄 `ROADMAP.md` / `STATE.md` 同步建立索引。
- **Next**: 可進一步將藍圖轉為高管簡報（Google Slides / PPT 大綱），或挑選其中任一子專案（如 `04-ai-gateway` + `05-token-accounting` MVP、或 `03-gpu-replanning` 硬體採購與 TCO 試算表）進入細部實作規格。
- **Blocker**: 無

### [2026-12-03 09:13] — 建立 `10-AI-Platform/` 五大 AI 子專案骨架與初始規格草案
- **Phase**: Phase 3 — 驗證與調整（03-06）
- **Status**: Complete
- **Done**: 建立 `10-AI-Platform/README.md`（整體架構關聯圖、建議推進順序、恢復指令）與 5 個獨立子專案：`01-ai-infrastructure`、`02-llm-planning`、`03-gpu-replanning`、`04-ai-gateway`、`05-token-accounting`，各自皆含初始規格與設計草案 `README.md` 及獨立 `.planning/{CONTEXT,ROADMAP,STATE}.md`；並同步更新根目錄 `.planning/STATE.md` 與 `.planning/ROADMAP.md`。
- **Next**: 選定第一個要切入的 AI 子專案（建議先從 `03-gpu-replanning` 現況盤點、`01-ai-infrastructure` 底座定調，或 `04-ai-gateway` + `05-token-accounting` 統一入口與計量開始）確認 Phase 0 待決策項目（D1~D5）。
- **Blocker**: 無

### [2026-09-23 20:35] — WorkingHard 公開 repo 同步本機（排除 Resume）
- **Phase**: Phase 3 — 驗證與調整（工作區索引）
- **Status**: Complete
- **Done**: 從公開 `WorkingHard` 移除 `07-Personal/Resume` gitlink，改由 `.gitignore` 排除；履歷只留私人 `chikai0712/resume`。其餘本機資料夾納入此次同步。
- **Next**: Resume 子專案回到 Phase 33-02；WorkingHard 以 origin/main 為準。
- **Blocker**: 無

### [2026-09-23 20:25] — Personal / Resume 已推送到私人 GitHub
- **Phase**: Phase 3 — 驗證與調整（工作區索引）
- **Status**: Complete（子專案遠端同步）
- **Done**: `07-Personal/Resume` 已 push 至 `https://github.com/chikai0712/resume`（private）。
- **Next**: Resume 子專案回到 Phase 33-02。
- **Blocker**: 無

### [2026-10-25 09:25] — 下載 CodeScan-Artex 開源專案
- **Phase**: Phase 3 — 驗證與調整（工作區索引）
- **Status**: Complete（開源專案下載）
- **Done**: 將 `https://github.com/Ernket/CodeScan-Artex` shallow clone 至 `06-DevTools/CodeScan-Artex`，目前 `main` 位於提交 `219775b`；工作樹乾淨。
- **Validation**: 本機 `HEAD` 與 `origin/main` 一致，已確認包含 `guard/`、`llmpool/`、`llmrec/`、`skills/`、`docker-compose.yml`、`install.sh` 等專案檔案。
- **Next**: 如需使用，再另行閱讀 README／安裝說明並建立本專案的使用規格。
- **Blocker**: 無。

## 工作區層級進度

- [x] **Phase 1**: GSD 框架整合（Cursor Rules + `.planning/` 初始化）
- [x] **Phase 2**: 子專案各自建立獨立 STATE.md + ROADMAP.md
- [ ] **Phase 3**: 驗證與調整（根據實際使用回饋優化規則）

---

### [2026-08-01 21:55] — Adaptive WAF Blueprint Milestone 2 完成（Chapter 5～8）
- **Phase**: Phase 3 — 驗證與調整
- **Status**: Complete（子專案 M2）
- **Done**: 將 Event Flow、Detection Flow、Closed-Loop Defense、Log Processing Framework 正式寫入 Blueprint；TOC 調整 M3 為 Chapter 9～13（含 Policy Database）。
- **Next**: 經確認後開始 Milestone 3（Policy Framework）
- **Blocker**: 無

### [2026-08-01 21:50] — 正式啟動 Adaptive WAF Closed-Loop Defense Blueprint（M1 Complete）
- **Phase**: Phase 3 — 驗證與調整
- **Status**: Complete（子專案 M1）
- **Done**: 新建 `06-DevTools/adaptive-waf-closed-loop-defense/`，完成 Architecture Blueprint V1.2 Draft Chapter 1～4（文件資訊、系統架構、九大元件、Log Source Framework），並建立獨立 GSD planning。
- **Next**: 經確認後開始 Milestone 2（Event / Detection / Closed-Loop Flow）
- **Blocker**: 無

### [2026-07-26 20:45] — 完成 SIEM 規則模板庫與實戰演練手冊
- **Phase**: Phase 3 — 驗證與調整
- **Status**: Complete
- **Done**: 
  - **SIEM 規則模板庫**：`defense/SIEM規則模板庫.md`（560 行），包含 15+ 個即用 SIEM 規則
    - Splunk 規則：SQL 注入（5 個）、XSS（3 個）、CSRF（2 個）、暴力破解（2 個）、異常行為（3 個）
    - ELK 規則：Query DSL 格式，完整可用
    - 通用查詢模式：攻擊趨勢分析、Top 攻擊者 IP、攻擊成功率分析
    - 告警設定範例：Splunk Alert、ELK Watcher
    - 規則維護指南：每週/每月維護 Checklist
  - **藍隊實戰演練手冊**：`defense/藍隊實戰演練手冊.md`（419 行）
    - 2 個日常維運場景（SQL 注入告警、異常登入）含完整處理流程
    - 桌面演練劇本：SQL 注入事件完整演練（含時間軸、問題、預期動作、評分標準）
    - 告警分類處理：優先級決策樹、常見告警處理指南
    - 快速決策樹：SQL 注入回應、帳號異常決策樹（視覺化）
    - 證據收集清單：Bash 腳本範例
    - 演練後檢討表：事件回應能力評估
  - **專案總結文件**：`專案總結.md` 完整記錄專案成果統計與學習路徑
  - **最終統計**：11 個 Markdown 文件、3,900+ 行、152 KB、100% 完成
- **Next**: 知識庫已完整，可依需求擴充其他漏洞類型（SSRF、命令注入、XXE 等）
- **Blocker**: 無

### [2026-07-26 20:10] — 新增藍隊防禦與偵測完整指南
- **Phase**: Phase 3 — 驗證與調整
- **Status**: Complete
- **Done**: 
  - **藍隊防禦專區上線**：在主筆記新增「藍隊防禦專區」章節，包含防禦文件索引、防禦優先級矩陣（P0-P3）、縱深防禦檢查清單（5 層防護）
  - **獨立防禦總覽文件**：`defense/藍隊防禦總覽.md` 涵蓋 SQL 注入、XSS、CSRF 三大漏洞的完整防禦與偵測方法
  - **防禦內容**：
    - 攻擊特徵識別（Pattern 清單）
    - 程式碼層級防禦（參數化查詢、輸出編碼、Token 驗證）
    - 基礎設施防禦（WAF 規則、資料庫權限、限流機制）
    - SIEM 偵測規則（Splunk/ELK 查詢範例）
    - 資料庫審計日誌
    - IDS/IPS 規則（Snort）
    - 告警條件與嚴重性分級
  - **事件回應 SOP**：6 階段標準作業流程（偵測 → 遏制 → 調查 → 根除 → 恢復 → 事後）
  - **維運檢查清單**：每日/每週/每月/每季檢查項目
  - **工具清單**：偵測工具與防禦工具對照表
  - **Notion 同步說明**：更新 README 加入三種同步方法的快速說明
- **Next**: 可繼續為 SSRF、命令注入、XXE 等其他漏洞新增藍隊防禦指南
- **Blocker**: 無

### [2026-07-26 19:45] — 完整擴充資安知識庫（v2.0 實戰版）
- **Phase**: Phase 3 — 驗證與調整
- **Status**: Complete
- **Done**: 
  - **主筆記升級至 v2.0**：大幅擴充 SQL 注入章節，新增 4 個實戰場景（登入繞過、UNION 查詢、Cookie 注入、Header 注入）含視覺化攻擊流程圖；新增多語言防禦範例（PHP/Python/Java/Node.js/Go/C#/Ruby）；新增防禦深度策略、靜態分析工具清單、參數化查詢限制與白名單驗證方案
  - **獨立章節文件**：
    - `vulnerabilities/XSS-跨站腳本攻擊實戰指南.md`（290 行）：三大分類對比、3 個實戰場景（留言板、搜尋框、DOM XSS）、繞過技巧大全、防禦完整方案、多框架範例
    - `vulnerabilities/CSRF-跨站請求偽造實戰指南.md`（603 行）：核心原理、3 個實戰場景（銀行轉帳、一鍵刪除、修改密碼）、6 種防禦方法（Token/SameSite/Double Submit/Referer/Custom Header/驗證碼）、CSRF vs XSS 對比表、框架內建防護
    - `tools/Burp-Suite-實戰使用手冊.md`（530 行）：基本設定、Proxy/Repeater/Intruder 實戰操作、SQL/XSS/CSRF 檢測流程、進階技巧、實戰案例、最佳實踐
    - `case-studies/真實漏洞案例分析.md`：4 個真實案例（電商 SQL 注入、社群 XSS、銀行 CSRF、API IDOR）含完整攻擊流程與修復建議
- **Next**: 可繼續擴充 SSRF、命令注入、XXE、反序列化、檔案上傳等漏洞專題
- **Blocker**: 無

### [2026-07-26 18:30] — 建立資安知識庫（Security Knowledge Base）
- **Phase**: Phase 3 — 驗證與調整
- **Status**: Complete
- **Done**: 在 `06-DevTools/security-knowledge-base/` 建立新的資安知識中心，包含：
  - `資安維運與漏洞總筆記.md`（主筆記）：資安工具 Master Checklist（30+ 工具分 6 大類）+ SQL 注入完整指南（攻擊來源、分類體系、Payload 拆解、參數化查詢防禦含 PHP 範例）
  - `README.md`（索引與使用指南）：目錄結構規劃、初學者/進階路徑、相關專案連結、貢獻指南與外部資源
  - 規劃未來擴充目錄：`vulnerabilities/`、`tools/`、`defense/`、`case-studies/`
- **Next**: 可依需求擴充其他漏洞類型（XSS、CSRF、SSRF 等）、工具深度手冊、防禦策略與真實案例分析
- **Blocker**: 無

---

### [2026-05-18 13:35] — 初始化 DNS/CDN Monitor planning 並建立 Multi-CDN RUM 規格任務
- **Phase**: Phase 3 — 驗證與調整
- **Status**: Complete
- **Done**: 為 `01-DNS-Monitoring/` 建立獨立 `.planning/CONTEXT.md`、`ROADMAP.md`、`STATE.md`，將其對外架構名稱統一定位為 `DNS/CDN Monitor`，並定義 `GlobalpingChecker` 為其子模組；同時建立 Multi-CDN + RUM 動態選路的規劃任務、Acceptance Criteria 與 phased roadmap，並把根目錄 `.planning/STATE.md` 索引補上該子專案恢復入口。
- **Next**: 補 `DNS/CDN Monitor` 能力地圖、RUM probe / decision / policy / observability 高階架構圖，以及 MVP / Beta / Production rollout 規格。
- **Blocker**: 尚未決定第一版採 client-side decision、server-assisted decision 或 hybrid 模式作為正式導入策略。

### [2026-05-18 13:05] — 根目錄 README 改寫為中英雙語極簡首頁版
- **Phase**: Phase 3 — 驗證與調整
- **Status**: Complete
- **Done**: 將根目錄 `README.md` 改寫為更適合作為 GitHub 首頁的中英雙語極簡版本，保留主架構圖、Workspace Mapping、Project Roles、Principles 與 Direction；並統一命名規則，將 `GlobalpingChecker` 視為 `01-DNS-Monitoring` 底下子模組，不再作為平行主類別。
- **Next**: 若需要，可再延伸成雙語完整版 README、主管簡報首頁版，或補 root README 與 `00-README.md` 的定位分工說明。
- **Blocker**: 無

### [2026-05-18 12:40] — 盤點工作區維運自動化與 AIOps 架構成熟度
- **Phase**: Phase 3 — 驗證與調整
- **Status**: Complete
- **Done**: 盤點 `01-DNS-Monitoring`、`02-Cloud-Deploy`、`06-DevTools`、`08-Database/DB-Automation`、`GlobalpingChecker`，確認工作區已具備跨交付層、監控層、資料層與治理層的維運自動化 skeleton，其中 `06-DevTools` + `08-Database/DB-Automation` 已明確納入 AIOps / AI-RAG / recommendation-only control-plane 設計；同時整理出目前仍偏 skeleton / 文件化、尚未形成 production-ready 閉環的缺口。
- **Next**: 若要繼續，可將本次盤點收斂成單一「AIOps Platform Master Blueprint」，再補 capability matrix、target operating model、integration roadmap 與 KPI / maturity scorecard。
- **Blocker**: 目前多數模組仍停留在 spec / template / local dry-run / scoped artifact 階段，尚未大規模接真實事件匯流排、CMDB/service catalog、ITSM、approval engine 與 production telemetry。

### [2026-05-16 12:10] — 建立根目錄 README 並整理 AI 維運整合架構
- **Phase**: Phase 3 — 驗證與調整
- **Status**: Complete
- **Done**: 依 AI 維運 / AIOps 討論內容建立根目錄 `README.md`，整理四層式架構說明、Mermaid 圖、MVP 導入順序、KPI 與履歷可用敘述，並補充 `.planning/ROADMAP.md` 任務紀錄。
- **Next**: 若需要，可再延伸為簡報版、美化 Mermaid 版或 AWS/GCP/K8s 技術棧對應版。
- **Blocker**: 無

### [2026-05-12 12:02] — 產出 SRE 履歷完整英文版
- **Phase**: Personal / Resume — 履歷整理
- **Status**: Complete
- **Done**: 依 `07-Personal/Resume/CK-SRE-Resume-2026.md` 內容擴寫英文完整版，輸出至 `07-Personal/Resume/CK-SRE-Resume-2026-EN-Full.md`，保留較多原始中文細節、段落結構與量化成果。
- **Next**: 可再依投遞需求裁切成 2-page ATS 版、SRE 版或 DevOps Manager 版。
- **Blocker**: LinkedIn/GitHub 仍待補；若投遞外商高階職缺，建議再做語氣與篇幅精修。

- **Phase**: Personal / Resume — 履歷整理
- **Status**: Complete
- **Done**: 讀取 `07-Personal/Resume/CK-SRE-Resume-2026.md`，整理成自然英文、可投遞的精簡版，輸出至 `07-Personal/Resume/CK-SRE-Resume-2026-EN.md`。
- **Next**: 若要投遞外商，可再細分為 Full SRE 版、DevOps Manager 版與 2-page ATS 版。
- **Blocker**: 目前為精簡英文版，尚未逐段完整保留所有原始中文細節；LinkedIn/GitHub 仍待補。

- **Phase**: Personal / Resume — 履歷整理
- **Status**: Complete
- **Done**: 分析 `202601 IT Director _ Solution Architect .pdf`，參考既有履歷 Markdown 版本，產出 `07-Personal/Resume/202601-IT-Director-Solution-Architect-履歷優化版.md`，包含履歷分析、定位建議、ATS 友善版內容與後續補強建議。
- **Next**: 視投遞職缺再拆分成 IT Director 版、Solution Architect 版或英文 ATS 版。
- **Blocker**: PDF 文字層抽取有限，已用 OCR 與既有 Markdown 交叉整理；LinkedIn/GitHub URL 尚待補。

- **Phase**: Phase 3 — 驗證與調整
- **Status**: In progress
- **Done**: 更新 `02-Cloud-Deploy/ec2-simple-website/user_data.sh.tftpl`，新增 Browser 版 dig 面板，可查 CNAME/A/AAAA 並推測目前是否經過常見 CDN。
- **Next**: 部署新 EC2 後以 `http://<Elastic-IP>` 驗證 Direct / EC2-Nginx，再接 DNS 後驗證 CDN/DNS 路徑。
- **Blocker**: 尚未實際 apply；DNS 管理位置未確認。

- **Phase**: Phase 3 — 驗證與調整
- **Status**: In progress
- **Done**: 為 `02-Cloud-Deploy` 建立 `.planning/STATE.md`、`ROADMAP.md`、`CONTEXT.md`，並新增 `ec2-simple-website/` Terraform 模組，可使用新 AWS profile `new-website` 在東京區域建立 EC2 + Nginx + Elastic IP。
- **Next**: 在 `02-Cloud-Deploy/ec2-simple-website/` 執行 `./deploy.sh` 進行新 AWS 帳號實機部署驗證。
- **Blocker**: 尚未確認 `clouddeployment168.site` DNS 管理位置；尚未實際 apply。

### [2026-03-26] — 各子專案建立獨立 planning 目錄
- **Phase**: 工作區架構優化
- **Status**: Complete
- **Done**:
  - `GlobalpingChecker/.planning/STATE.md` + `ROADMAP.md` 建立
  - `03-Data-Analytics/Cloudflare-DNS-data/.planning/STATE.md` + `ROADMAP.md` 建立
  - `03-Data-Analytics/XE-Rate-Scraper/.planning/STATE.md` + `ROADMAP.md` 建立
  - `Cloudflare DNS data` 目錄更名為 `Cloudflare-DNS-data`（移除空格）
  - 根目錄 STATE.md / ROADMAP.md 改為索引模式
  - `state-tracking.mdc` 更新，加入子專案 planning 規則
- **Next**: 各子專案依需求繼續開發
- **Blocker**: 無

### [2026-04-11 16:38] — 新增 FortiGate FW2 HA 換機 Runbook
- **Phase**: Phase 3 — 驗證與調整
- **Status**: In progress
- **Done**: 建立 `docs/firewall-cutover-jkopay/FW2_HA_Replacement_Runbook.md`，內容包含 HA 建置、路由/NAT 驗證、Smoke Test、回滾條件與拓樸示意。
- **Next**: 依現場型號與實際介面名稱（port/VLAN）替換模板中的參數，進行切換窗預演。
- **Blocker**: 待補現場設備型號、FortiOS 版本與實際 DB Port/白名單來源 IP 清單。

### [2026-04-11 16:40] — Runbook 補充名詞與設計理由
- **Phase**: Phase 3 — 驗證與調整
- **Status**: In progress
- **Done**: 更新 `docs/firewall-cutover-jkopay/FW2_HA_Replacement_Runbook.md`，新增 Glossary（HA、SNAT、next-hop、BPDU Guard 等）與每個步驟「為什麼要這樣做」說明。
- **Next**: 依現場設備型號補齊指令差異（Cisco/FortiSwitch）與正式 IP/白名單參數。
- **Blocker**: 尚未取得現場交換器型號與 DB 埠清單。

### [2026-04-11 16:42] — 補充常見錯誤與排障章節
- **Phase**: Phase 3 — 驗證與調整
- **Status**: In progress
- **Done**: 在 `docs/firewall-cutover-jkopay/FW2_HA_Replacement_Runbook.md` 新增「常見錯誤與對應症狀」章節，涵蓋 SNAT 漂移、DB ACL、HA flap、STP 誤設、非對稱路由與現場排障順序。
- **Next**: 依實際設備命令語法補上 switch 品牌別檢查指令（Cisco/FortiSwitch）。
- **Blocker**: 仍需現場交換器型號資訊以完成品牌別指令稿。

### [2026-04-11 16:44] — 新增 On-call 快速決策表
- **Phase**: Phase 3 — 驗證與調整
- **Status**: In progress
- **Done**: 在 Runbook 新增「故障 -> 指令 -> 判斷標準 -> 回復動作」表格與回滾/觀察決策門檻，方便現場 on-call 快速處置。
- **Next**: 依現場交換器品牌補上對應 show/debug 指令（Cisco/FortiSwitch）。
- **Blocker**: 缺少交換器品牌與型號資訊。

### [2026-04-11 17:25] — 補充 AP/DB 跨平台影響章節
- **Phase**: Phase 3 — 驗證與調整
- **Status**: In progress
- **Done**: 在 Runbook 新增「影響 AP 與 DB 的規劃重點（跨平台）」章節，涵蓋共同檢查項與實體機/VMware/Kubernetes 各自風險與檢查指令。
- **Next**: 依現場系統清單補上實際 namespace、DB port、vSwitch/Port Group 名稱。
- **Blocker**: 待取得現場 AP/DB 資訊清單（平台分布與網段）。

### [2026-04-11 17:29] — 新增三階段 AP/DB 可打勾檢查清單
- **Phase**: Phase 3 — 驗證與調整
- **Status**: In progress
- **Done**: 在 Runbook 新增「切換前/切換中/切換後」三階段檢查清單，並按實體機/VMware/K8s 細分檢查項與回滾觸發條件。
- **Next**: 依現場實際 DB 類型與命名補上具體參數（DB_PORT、namespace、Port Group）。
- **Blocker**: 尚缺現場資產清單與實際參數。

### [2026-04-13 15:40] — 升級 SOP（最短停機導向）
- **Phase**: Phase 3 — 驗證與調整
- **Status**: In progress
- **Done**: 在 Runbook 新增第 14 章「SOP 升級版（最短停機導向）」，補強切換前/中/後與回滾流程，納入 DNS/hosts 快取、連線池重試風暴、K8s probe 與平台差異處置。
- **Next**: 依現場實際應用框架（Java/.NET/Node）補上具體 connection pool 參數建議值。
- **Blocker**: 尚未取得應用框架版本與現行連線池設定。

### [2026-04-13 15:46] — 新增權限管控與 Break-Glass 章節
- **Phase**: Phase 3 — 驗證與調整
- **Status**: In progress
- **Done**: 在 Runbook 新增第 15 章「權限與資安管控（Automation Governance）」，包含 RBAC/SoD、Secrets 管理、最小權限、微切分、審計追溯與 Break-Glass SOP。
- **Next**: 與資安/網管確認現場 PAM、CI/CD 與 Runner 網段實際控制策略並填入實參。
- **Blocker**: 尚缺 PAM/CI 權限模型與網路 ACL 現況資料。

### [2026-05-05] — 更新 00-README.md 為完整專案分類索引
- **Phase**: Phase 3 — 驗證與調整
- **Status**: Complete
- **Done**: 重寫 `00-README.md`，包含 8 大分類目錄詳解、根目錄獨立專案、GSD 進度追蹤、技術棧統計與快速導航。
- **Next**: 無特定後續，視需求繼續開發各子專案。
- **Blocker**: 無

### [2026-04-13 19:06] — 產出 FW2 技術規劃摘要版
- **Phase**: Phase 3 — 驗證與調整
- **Status**: In progress
- **Done**: 新增 `docs/firewall-cutover-jkopay/FW2_Technical_Summary.md`，彙整 FW2 架構規劃、最短停機策略、AP/DB 連動風險、回滾門檻與治理要求。
- **Next**: 將摘要版中的 KPI/門檻值改為現場正式值（交易成功率、觀察窗口、回滾 SLA）。
- **Blocker**: 仍待業務與值班團隊確認正式 KPI 門檻與告警策略。

### [2026-07-27 22:50] — 建立 AI 自主攻防架構完整指南
- **Phase**: Phase 3 — 驗證與調整
- **Status**: Complete
- **Done**:
  - **AI 自主攻防架構 - HexStrike MCP 完整指南**（15K, 561 行）：Cherry Studio + Ollama/DeepSeek + HexStrike MCP + Kali Linux 整合架構
  - **核心能力**：
    - 動態武器生成（Nuclei YAML + Python Exploit）
    - 代碼自愈機制（自動分析錯誤並修正重試）
    - 閉環工作流程（分析 ➔ 撰寫 ➔ 執行 ➔ 驗證 ➔ 修復 ➔ 重試）
  - **完整內容**：
    - 架構概述與核心突破
    - 環境準備（Kali + Cherry Studio 設定）
    - 2 個完整實戰流程（Nuclei 模板開發 + Python Exploit 自愈）
    - 最佳實踐（環境隔離、依賴管理、日誌記錄、成果管理）
    - 安全控制（權限管理、審計監控、緊急中斷）
    - 進階場景（0-Day 挖掘、跨協定攻擊鏈）
  - **更新文件**：主筆記與 README 加入 AI 架構連結
  - **Notion 同步**：使用 v2.0 腳本成功完成 23 個檔案同步（分批上傳，突破 100 blocks 限制）
- **Next**: 可依需求補建 A03/A04/A07 對應的獨立漏洞指南（身份驗證失效、加密機制失效、供應鏈安全）
- **Blocker**: 無

### [2026-07-27] — 建立 OWASP Top 10 2025 深度剖析專區
- **Phase**: Phase 3 — 驗證與調整
- **Status**: Complete
- **Done**:
  - **新建 `frameworks/OWASP/` 目錄**：建立資安框架專區
  - **OWASP Top 10 2025 深度剖析**（856 行）：完整 A01-A10 威脅解析、SDLC 縱深防禦矩陣、DevSecOps 自動化流水線、安全成熟度評估、前瞻性資安治理建議
  - **威脅與漏洞對照表**：OWASP Top 10 與本知識庫 9 個漏洞指南的快速對照表、待建立漏洞優先級清單
  - **更新主筆記**：加入 OWASP Top 10 連結與框架章節
  - **更新導覽索引**：新增框架與標準章節
  - **更新 README**：更新目錄結構與文件清單
  - **Notion 同步**：遇到 403 Forbidden（Integration 需要重新授權頁面存取權限）
- **Next**: 完成 Notion Integration 授權後重新同步；可繼續建立 A03/A04/A07/A08 對應的獨立漏洞指南
- **Blocker**: Notion Integration 需要在頁面 `15ce8b22c10981598c0ac30c80bd1f29` 重新授權

### [2026-07-26 21:30] — 新增支付邏輯漏洞完整指南
- **Phase**: Phase 3 — 驗證與調整
- **Status**: Complete
- **Done**: 
  - **支付邏輯漏洞完整指南**：新增 `vulnerabilities/支付邏輯漏洞完整指南.md`
  - **10 大常見漏洞**：金額篡改、負數攻擊、競態條件、IDOR、簽章驗證、幣別竄改、整數溢位、Cookie 儲存、重複退款、前端驗證繞過
  - **6 大進階場景**：競態條件詳解、金流回調驗證、越權綁定、負數型態異常、幣別匯率漏洞、退款邏輯異常
  - **防禦架構**：6 層縱深防禦（前端驗證 → 後端驗證 → 業務邏輯 → 併發控制 → 金流驗證 → 監控告警）
  - **安全實踐**：完整 PHP 程式碼範例（參數化查詢、行級鎖、Redis 分散式鎖、簽章驗證、冪等性設計）
  - **測試方法**：Burp Suite 手動測試、Python 自動化測試腳本
  - **解決 pip 問題**：使用 `pip3` 成功安裝 Notion 同步依賴
  - **更新主筆記**：將支付邏輯漏洞加入「已完成的漏洞指南」清單
- **Next**: 可繼續擴充 SSRF、命令注入、XXE、API 安全等其他漏洞類型
- **Blocker**: 無


### [2026-12-02 00:43] — AI Video Studio（EP01 PHP2Shell）畫面與腳本定版並推送 GitHub
- **Phase**: Phase 3 — 驗證與調整（子專案進度同步）
- **Status**: Paused（已推送至 `WorkingHard`，明天接續定案台灣新聞男主播聲線）
- **Done**: 完成 `07-Personal/ai-video-studio/` 活潑彩底粗框漫畫風 Remotion 元件庫、硬核開場→餐廳對位反轉 12 幕精簡自然口語腳本、3 段 ComfyUI `Wan 2.2` 小劇場影片插槽與乾淨字幕（背景注音不外顯）；完整記錄多組本地 TTS 試聽結果於子專案 `STATE.md`。
- **Next**: 明天擇一完成台灣新聞男主播聲線（參考音檔 Voice Clone / MediaTek `BreezyVoice` / ComfyUI `FishAudio`）並輸出 EP01 1080p MP4。
- **Blocker**: 待定案台灣新聞男主播聲音來源。

### [2026-12-01 22:52] — 建立 AI Video Studio（Remotion 元件庫）與 EP01 PHP2Shell 完整 5 分鐘分鏡專案
- **Phase**: Phase 3 — 驗證與調整（新子專案啟動）
- **Status**: Complete（Phase 1～3 完成，待錄音進入 Phase 4）
- **Done**: 在 `07-Personal/ai-video-studio/` 建立獨立 GSD planning、EP01（PHP2Shell：`CVE-2026-109618` / `CVE-2026-109619`）完整 5 分鐘逐字稿與 `episode.json`，並建置明亮技術簡報風 Remotion 元件庫（12 元件 + `srt-to-captions.mjs`）；通過 `tsc --noEmit` 並實際渲染 5 張 1080p 關鍵畫面完成視覺驗收。
- **Next**: 使用者檢視 `npm run studio` 預覽並錄製旁白後，匯入 `voiceover.mp3` 與 Whisper SRT 輸出正式 5 分鐘 MP4。
- **Blocker**: 無

### [2026-11-01] — 飛書影片製作資料研究
- **Phase**: Phase 3 — 驗證與調整（臨時資料研究，未啟動開發）
- **Status**: Blocked（來源內容尚不可讀取）
- **Done**: 已讀取根目錄 STATE.md 與 ROADMAP.md；嘗試開啟指定飛書文件，瀏覽器連線不可用；直接 HTTP 存取轉往飛書登入頁，尚未取得文件內文或影片。
- **Source**: https://my.feishu.cn/wiki/ZXgvwHFcpige4EkNNXxcYKfmn1d
- **Next**: 取得可公開閱讀的文件連結、匯出文件或貼上的內容後，研究影片製作流程、工具、提示詞及可重現步驟。
- **Blocker**: 目前存取方式需要登入；尚無來源內容可供分析。
