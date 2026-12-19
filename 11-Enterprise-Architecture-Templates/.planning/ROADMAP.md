# ROADMAP — 11-Enterprise-Architecture-Templates

## Phase 1: 專案規格與總覽架構 ✅
- [x] 01-01: 建立 `.planning/{CONTEXT,ROADMAP,STATE}.md` 與根目錄 `README.md`（含 Mermaid 全局架構圖）

## Phase 2: 模組一 & 模組二（技術治理 / FinOps ＋ 事件驅動資料中台） ✅
- [x] 02-01: `01-tech-governance-finops/`（ADR、OpenAPI 契約、冪等中介層＋測試、FinOps 標籤與成本路由）
- [x] 02-02: `02-event-driven-data-platform/`（Docker Compose、Debezium MySQL/MSSQL CDC、Avro Claim-Check Schema、Flink Async I/O + Lettuce + Resilience4j Java 範本、ClickHouse DDL、Python 模擬器＋測試）

## Phase 3: 模組三（DevSecOps CI/CD 與容器供應鏈） ✅
- [x] 03-01: `03-devsecops-supply-chain/`（GitLab CI、GitHub Actions、Harbor 策略、Argo CD、Kyverno 驗簽、Vault ESO、`sem` 規則、Falco 規則、DORA 5 計分卡）

## Phase 4: 模組四 & 模組五（資安治理 / MITRE ATT&CK ＋ AI 平台 / DDoS / Multi-CDN） ✅
- [x] 04-01: `04-security-governance-mitre/`（30/60/90 天 Playbook、Sigma 規則、抗基準線污染風險評分引擎＋測試、MITRE ATT&CK Enterprise v20 Layer JSON、DeTT&CT、Atomic Red Team、無感抗撞庫策略）
- [x] 04-02: `05-enterprise-ai-ddos-multicdn/`（Envoy AI Gateway、AI Stack Docker Compose、分級路由＋Golden Dataset 檢核＋測試、三層 DDoS 與 eBPF/XDP 範本、Web Multi-CDN Racer JS、App Bootstrap JSON、防震盪調度器＋測試）

## Phase 5: 全域驗證、索引更新與推送 PR 分支 ✅
- [x] 05-01: 建立 `scripts/verify_all.py` 執行語法、單元測試、脫敏與機密檢查（跑了 116／共 116 全數通過）
- [x] 05-02: 更新根目錄 `.planning/{ROADMAP,STATE}.md` 與 `README.md`，提交至 `feat/enterprise-service-templates` 並推送至 `origin`

## Phase 6: 範本審查修正與去除 CTO 字樣 ✅
- [x] 06-01: 移除所有 CTO 字樣（`01-cto-governance-finops/` → `01-tech-governance-finops/`、ADR Decision Makers、Playbook 名稱、README / CONTEXT）
- [x] 06-02: 修正語法與可執行性錯誤（ATT&CK v19+ T1562.001 → T1685、Sigma 2.0 correlation、Kafka KRaft、ClickHouse TTL、Debezium 唯讀 Replica、pom 編譯層級與 shade、XDP 編譯、AI 路由 fail-closed 等）
- [x] 06-03: 新增線上遊戲（APT41 + Winnti）與金流（APT38）威脅輪廓 Navigator 圖層及產生腳本 `scripts/build_threat_layers.py`
