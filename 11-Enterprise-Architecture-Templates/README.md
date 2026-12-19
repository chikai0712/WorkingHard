# Enterprise Architecture Service Templates

> 以 **「穩地基、打通生態、控住風險」** 為主軸的企業級服務架構範本套件，涵蓋 **CTO 治理與 FinOps、事件驅動資料中台、DevSecOps CI/CD 與供應鏈、資安治理與 MITRE ATT&CK、企業 AI 平台與現代 DDoS / Multi-CDN** 五大領域。

所有配置與程式碼均已完成去識別化處理，可直接作為企業內部落地範本、架構評審基線或團隊起手式（Starter Kit）。

---

## 全局架構總覽

```mermaid
flowchart TB
    subgraph Edge["邊緣防禦與流量調度 (05-enterprise-ai-ddos-multicdn)"]
        DDoS["Anycast 雲端清洗 + 源站隱身(IPv6)"] --> WAAP["WAAP (JA3/JA4 + 行為防住宅代理)"]
        WAAP --> XDP["eBPF/XDP 內層防洪水 + 核心隔離"]
        CDN["Multi-CDN 雙端調度 (Web Promise.any / App Bootstrap)"] --> WAAP
    end

    subgraph Core["既有核心業務與資料中台 (01 & 02)"]
        OLTP["核心 OLTP (MySQL Replica / MS SQL CDC)"] -->|Debezium CDC| Kafka["Kafka + Schema Registry (Group_UUID / Claim-Check)"]
        Kafka --> Flink["Flink Async I/O + Lettuce Redis + Resilience4j 獨立斷路器"]
        Flink -->|正常資料| CH["ClickHouse (ReplacingMergeTree 去重)"]
        Flink -->|DEGRADED| Retry["Retry Topic + 人工複檢"]
        CH -->|冷資料歸檔| Lake["Data Lake (Spark / Parquet)"]
    end

    subgraph DevSecOps["DevSecOps 供應鏈與治理 (03)"]
        PR["PR 快掃: Gitleaks / Semgrep / Trivy / Contract / sem"] --> DEV["DEV 整合: Schemathesis / Noir / ZAP"]
        DEV --> Build["Build: Kaniko + Trivy + Syft SBOM + Cosign + sem certify"]
        Build --> Harbor["Harbor (不可變 Tag + 簽章)"]
        Harbor --> GitOps["Argo CD + Kyverno 驗簽 + Vault ESO"]
        GitOps --> Runtime["Runtime: Falco / Tetragon / Wazuh"]
    end

    subgraph SecOps["資安治理與 MITRE ATT&CK (04)"]
        SIEM["Sigma 規則 + UEBA + 紅線政策 + 基準線防污染"] --> ATTCK["MITRE ATT&CK v20 (15 戰術) + DeTT&CT + Atomic Red Team"]
    end

    subgraph AI["企業級 AI 安全平台 (05)"]
        AIGW["Envoy AI Gateway (敏感詞過濾 / Shadow AI / FinOps Token Showback)"]
        AIGW -->|機密/低延遲| LocalLLM["地端 vLLM + GPU + Qdrant RAG + MCP (sem mcp)"]
        AIGW -->|複雜非機密| CloudLLM["雲端模型 + Golden Dataset 幻覺檢核"]
    end

    XDP --> Core
    Runtime --> SIEM
    Core --> AI
```

---

## 五大模組導覽

| 模組目錄 | 核心主題 | 內含可驗證範本 |
| :--- | :--- | :--- |
| [`01-cto-governance-finops/`](./01-cto-governance-finops/) | CTO 進場定調、契約先行、冪等與 FinOps | ADR、OpenAPI 3.1 契約、Python 冪等中介層（含單測）、Showback 標籤政策與成本路由規則 |
| [`02-event-driven-data-platform/`](./02-event-driven-data-platform/) | 低衝擊事件驅動資料中台 | Docker Compose、Debezium MySQL/MSSQL CDC、Avro Claim-Check Schema、Flink Async I/O + Lettuce + Resilience4j Java 骨架、ClickHouse DDL、Python 模擬器（含單測） |
| [`03-devsecops-supply-chain/`](./03-devsecops-supply-chain/) | DevSecOps CI/CD 與容器供應鏈 | GitLab CI / GitHub Actions 4 階段管線、Harbor 政策、Argo CD、Kyverno 驗簽、Vault ESO、`sem` 規則、Falco 規則、DORA 5 計分卡 |
| [`04-security-governance-mitre/`](./04-security-governance-mitre/) | 資安治理、異常偵測與 MITRE ATT&CK v20 | 30/60/90 天接手 Playbook、Sigma 規則、抗基準線污染風險評分引擎（含單測）、ATT&CK v20 Navigator Layer、DeTT&CT、Atomic Red Team、無感抗撞庫 |
| [`05-enterprise-ai-ddos-multicdn/`](./05-enterprise-ai-ddos-multicdn/) | 企業 AI 安全平台、三層 DDoS 與 Multi-CDN | Envoy AI Gateway、AI Stack Compose、分級路由與 Golden Dataset 檢核（含單測）、三層 DDoS 規則、eBPF/XDP 示範、Web JS 競速、App Bootstrap、防震盪調度器（含單測） |

---

## 快速驗證

執行單一驗證腳本，檢查全部 YAML / JSON / Avro 語法、Python 單元測試、以及脫敏與機密防洩漏規則：

```bash
python3 scripts/verify_all.py
```

---

## 設計準則

1. **低衝擊原則**：絕不直接對核心 OLTP 交易庫下重型分析查詢；透過 CDC 日誌與 Read Replica 擷取事件。
2. **故障隔離與可降級**：每家子公司獨立斷路器、快取 Fail-Open、隨機 TTL 防雪崩、異常走 `DEGRADED` Retry Topic 不拖垮主流。
3. **契約與供應鏈左移**：PR 階段 10–15 分鐘內完成靜態契約與安全掃描；未經 Trivy 掃描與 Cosign 簽章的映像檔禁止進入 Production。
4. **防偽與資料主權**：異常偵測硬性紅線不交由動態模型學習以防帶病污染；機密資料強制經由 AI Gateway 路由至地端 vLLM。
