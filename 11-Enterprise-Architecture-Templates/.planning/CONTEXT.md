# CONTEXT — 11-Enterprise-Architecture-Templates

## 專案目標

將企業級 CTO 技術架構藍圖收斂為**可閱讀、可驗證、可直接套用的服務範本 Monorepo**，涵蓋五大核心領域：

1. **CTO 治理、契約先行與 FinOps**（ADR、OpenAPI 契約、冪等中介層、Showback 標籤與成本路由）
2. **事件驅動資料中台**（Debezium CDC、Kafka + Schema Registry Avro Claim-Check、Flink Async I/O + Lettuce Redis + Resilience4j 獨立斷路器、ClickHouse ReplacingMergeTree 去重）
3. **DevSecOps CI/CD 與容器供應鏈**（GitLab CI / GitHub Actions、Harbor、Kaniko、Trivy、Syft SBOM、Cosign、OWASP Noir/ZAP、Schemathesis、`sem`、Argo CD、Kyverno、Vault + ESO、Falco、DORA 5 指標）
4. **資安治理、異常偵測與 MITRE ATT&CK**（6 大面向、30/60/90 天接手路線、Sigma 規則、抗基準線污染風險評分、ATT&CK Enterprise v20 15 大戰術 Navigator Layer、DeTT&CT、Atomic Red Team、無感抗撞庫）
5. **企業級 AI 平台與現代 DDoS / Multi-CDN**（Envoy AI Gateway、vLLM + Qdrant + MCP、Golden Dataset 檢核、三層 DDoS + eBPF/XDP、Web `Promise.any` + `AbortController` 競速、App Bootstrap 分片續傳與防震盪調度）

## 去識別化規範（Public Repo Safety）

本專案推送至公開 GitHub Repo，所有企業與子公司識別代號皆採用中性通用名稱：

| 通用欄位／元件代號 | 說明 |
| :--- | :--- |
| `Group_UUID` | 集團統一識別碼 |
| `Game_UID` | 遊戲事業體帳號識別碼 |
| `Wallet_ID` | 點數／錢包事業體帳號識別碼 |
| `Ticket_No` | 票務／娛樂事業體會員編號 |
| `cb-game` / `cb-wallet` / `cb-cinema` | 各子公司獨立斷路器實例名稱 |

## 驗收原則

- 所有 YAML、JSON、Avro（`.avsc`）設定檔必須通過語法解析驗證。
- 所有 Python 服務範本與核心邏輯必須附帶 `unittest` 並全數通過。
- 自動掃描禁止任何硬編碼憑證、Token 或未脫敏特定企業名稱。
