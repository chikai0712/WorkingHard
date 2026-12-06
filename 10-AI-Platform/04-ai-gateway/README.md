# 04 — AI Gateway 建置（AI Gateway）初始規格與設計草案

> 狀態：Phase 0 — 需求與閘道選型（Draft v0.1）
> Planning 目錄：[CONTEXT.md](./.planning/CONTEXT.md) ｜ [ROADMAP.md](./.planning/ROADMAP.md) ｜ [STATE.md](./.planning/STATE.md)

---

## 1. 架構定位

本專案建置企業內部的**統一 AI 流量閘道（AI Control Plane / API Gateway）**，作為所有內部應用、Agent、IDE 與開發團隊存取自建 LLM（`02-llm-planning`）及外部商業模型 API（OpenAI / Anthropic / Gemini / Bedrock / Azure OpenAI）的**唯一入口**。

透過統一閘道解決：API Key 散落外洩、缺乏模型切換與容錯、無法限流防呆、敏感資料外流（PII / 密鑰）、以及用量無法歸屬到團隊/專案等問題。

### 涵蓋範圍

1. **統一介面與協議轉換（Unified OpenAI-Compatible API）**：對內提供統一 `/v1/chat/completions`、`/v1/responses`、`/v1/embeddings` 端點與邏輯模型別名（如 `corp-fast`、`corp-coding`、`corp-reasoning`），隱藏底層 Provider 差異。
2. **智慧路由與容錯（Routing, Load Balancing & Fallback）**：
   - 支援加權輪詢、延遲感知、成本優先路由
   - 支援跨端點/跨供應商自動重試、熔斷（Circuit Breaker）與 Fallback（例如自建集群超載時可控降級或切換備援端點）
3. **身份驗證、租戶與配額（AuthN/AuthZ & Rate Limiting）**：
   - Virtual Key（對應 `org / team / project / app / env` 標籤）與 SSO/OIDC 整合
   - RPM（每分鐘請求數）、TPM（每分鐘 Token 數）、併發數與單次請求 Max Tokens 限制
   - 模型白名單（特定團隊只能呼叫核准模型）
4. **安全防護與快取（Guardrails & Caching）**：
   - 輸入/輸出 PII 偵測與遮罩（如身分證、信用卡、API Key、內部密碼）
   - Prompt Injection 基礎防護與違禁內容攔截
   - 語意/精確快取（Exact / Semantic Cache，視業務需求啟用）
5. **可觀測性與計量輸出（Audit & Telemetry）**：
   - 每筆請求產生唯一 `request_id` / `trace_id`，將完整非敏感 Metadata 與 Token Usage 事件可靠輸出給 `05-token-accounting`。

---

## 2. 參考架構圖

```mermaid
flowchart LR
    subgraph Clients["呼叫端"]
        C1["內部業務系統"]
        C2["AI Agent / Workflow"]
        C3["開發者 IDE / CLI"]
    end

    subgraph Gateway["AI Gateway Cluster (HA)"]
        AUTH["Virtual Key / OIDC<br/>租戶與模型白名單"]
        RL["Rate Limiter (Redis)<br/>RPM / TPM / 預算熔斷檢查"]
        GR["Guardrails Hook<br/>PII / Secret 遮罩與政策檢查"]
        RT["Model Router & Fallback<br/>模型別名 / 熔斷 / 重試"]
        EMIT["Async Usage Emitter<br/>(Kafka / Redis Stream / Webhook)"]
    end

    subgraph Upstreams["上游模型提供者"]
        INT["02-llm-planning<br/>自建 LLM / Embedding"]
        EXT1["OpenAI / Azure OpenAI"]
        EXT2["Anthropic / Bedrock / Gemini"]
    end

    subgraph Downstream["治理與計費"]
        TOK["05-token-accounting<br/>Token 計量與計費系統"]
        AUD["Audit Log / Prometheus / OTel"]
    end

    Clients --> AUTH --> RL --> GR --> RT
    RT --> INT
    RT --> EXT1
    RT --> EXT2
    RT -.-> EMIT
    EMIT --> TOK
    EMIT --> AUD
    TOK -.->|"超額封鎖 / 配額同步"| RL
```

---

## 3. 技術選型清單（候選比較）

| 候選方案 | 語言 / 架構 | 優勢 | 潛在限制 | 適用評估 |
|---------|-----------|------|---------|---------|
| **LiteLLM Proxy** | Python (FastAPI) + Postgres + Redis | 生態最成熟、支援 100+ Provider、內建 Virtual Key / Team / Budget / Callback、落地最快 | Python 在極高 QPS（數千+）時延遲與記憶體開銷高於 Go/Rust | **MVP 與企業內部快速落地首選** |
| **Envoy AI Gateway** | Go + Envoy Proxy (K8s Gateway API) | 雲原生標準、極低延遲、高併發、與 K8s Gateway API 原生整合 | 專案相對較新，開箱即用的 UI / 租戶管理功能較少 | 適合高度 K8s 原生且追求極致效能團隊 |
| **Bifrost / One API / New API** | Go | 單二進位效能佳、部署簡單、支援多供應商與 Token 額度管理 | 企業級 Guardrails / OTel / 複雜路由擴充性需再評估 | 適合輕量高併發代理場景 |
| **Kong AI Gateway / Higress** | Lua/Go + Nginx/Envoy | 既有用戶可沿用 API Gateway 維運體系、企業外掛豐富 | 進階功能可能涉及企業版授權或較重配置 | 若公司既有 Kong/Higress 可優先評估 |
| **Portkey Gateway** | TypeScript / Node.js | 輕量、路由與 Fallback 語法靈活、支援 Guardrails 外掛 | 多租戶治理與後台需自建或用商業版 | 適合做純路由代理層搭配自建控制面 |

---

## 4. 待決策項目（Open Decisions）

- [ ] **D1 — 閘道核心選型**：要以「快速落地且功能完整（如 LiteLLM Proxy）」優先，還是以「極低延遲與 K8s Gateway API 原生（如 Envoy AI Gateway / Higress / Go 閘道）」優先？
- [ ] **D2 — 上游模型清單**：第一階段需對接哪些外部商業 API（OpenAI / Azure / Anthropic / Gemini / Bedrock）與自建端點？
- [ ] **D3 — 內容稽核與隱私政策**：Gateway 是否需要記錄 Prompt / Completion 原文做合規稽核，還是僅記錄 Metadata + Token 數（不落盤對話原文）？
- [ ] **D4 — Guardrails 範圍**：第一階段是否就要啟用 PII / Secret 自動偵測阻斷，還是先以監控告警（Audit-only）模式上線？
- [ ] **D5 — 熔斷與降級策略**：當租戶預算超限（由 `05-token-accounting` 通知）時，是要硬阻斷（HTTP 429/402）、自動降級到較便宜/自建模型，還是僅告警放行？

---

## 5. 跨專案介面定義

| 對接子專案 | 本專案提供什麼 | 需要對方提供什麼 |
|-----------|--------------|----------------|
| `01-ai-infrastructure` | Gateway / Redis / Postgres 部署資源與 Egress 域名清單 | HA 節點池、TLS 憑證、Secret 注入、網路隔離 |
| `02-llm-planning` | 統一流量入口、認證、限流、熔斷與健康檢查 | 自建模型端點清單、模型能力與併發上限 |
| `03-gpu-replanning` | 實際流量尖離峰與各模型請求分布指標 | GPU 叢集超載狀態（觸發 Overflow 路由參考） |
| `05-token-accounting` | 準確且具冪等性（`request_id`）的 Usage Event（含租戶、模型、各類 Token、狀態碼、延遲） | 預算超限/配額更新指令（回寫限流或降級規則） |
