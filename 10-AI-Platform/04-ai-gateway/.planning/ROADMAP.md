# Roadmap: 04-ai-gateway（AI Gateway 建置）

## Overview

打造穩定、低延遲且具完整租戶治理能力的統一 AI 流量入口，串聯自建模型與外部商業 API，並為 `05-token-accounting` 提供可靠的計量資料來源。

---

## Phases

### Phase 0: 需求與閘道選型 🔲
**Goal**: 確定功能優先順序、隱私稽核原則與 Gateway 核心框架選型。
- [ ] 00-01: 確認 D1~D5 待決策項目（選型偏好、上游清單、Prompt 留存政策、Guardrails、超額策略）
- [ ] 00-02: 完成候選方案（LiteLLM / Envoy AI Gateway / Higress / Bifrost）POC 對比評估
- [ ] 00-03: 產出 AI Gateway 選型定案與租戶權限階層模型（Org → Team → Project → Key）

**Acceptance Criteria**:
- 選定單一主閘道架構並說明取捨依據（效能、維護成本、生態整合）
- 定義清楚租戶 Metadata 標籤規範（與 `05-token-accounting` 完全對齊）

---

### Phase 1: 閘道架構與事件介面規格設計 🔲
**Goal**: 定義路由、容錯、限流、Guardrails 與 Usage Event Schema。
- [ ] 01-01: 定義邏輯模型別名（Logical Model Alias）與路由/Fallback 規則表
- [ ] 01-02: 設計 Virtual Key 發行/撤銷流程與 RPM/TPM 限流規格
- [ ] 01-03: 與 `05-token-accounting` 共同簽核 Usage Event Schema（含 `request_id` 冪等鍵與 Streaming 處理）
- [ ] 01-04: 設計 PII / Secret 偵測與隱私日誌遮罩規則

**Acceptance Criteria**:
- Usage Event Schema 版本化定稿，涵蓋一般、串流、快取、失敗與重試請求
- 明確定義健康檢查、熔斷門檻與回退條件

---

### Phase 2: AI Gateway 建置與整合驗證（MVP） 🔲
**Goal**: 部署高可用 AI Gateway，接通首批自建/外部模型並打通計量事件管線。
- [ ] 02-01: 以宣告式配置（Helm / Compose / Terraform）部署 Gateway + Redis + DB
- [ ] 02-02: 接通外部商業模型與 `02-llm-planning` 自建端點，驗證路由與 Fallback
- [ ] 02-03: 驗證 Virtual Key、模型白名單與 RPM/TPM 限流
- [ ] 02-04: 串接 Usage Event 輸出至 `05-token-accounting`，驗證無漏單與冪等性

**Acceptance Criteria**:
- 非串流與串流（SSE）請求皆能正確路由、容錯並完整產出 Usage Event
- 閘道本身額外增加的 P95 延遲符合目標（例如 `< 30–50ms`）

---

### Phase 3: 安全強化、壓測與生產營運 🔲
**Goal**: 啟用 Guardrails、預算熔斷閉環與完整維運告警。
- [ ] 03-01: 啟用 PII / Secret 防護（Audit → Enforce 漸進切換）
- [ ] 03-02: 實作來自 `05-token-accounting` 的預算超限降級/熔斷聯動
- [ ] 03-03: 完成高併發壓測、故障演練（Redis/上游中斷）與維運 Runbook

---

## Progress

| Phase | 完成 | 狀態 |
|-------|------|------|
| 0. 需求與閘道選型 | 0/3 | 🔲 Pending |
| 1. 閘道架構與事件介面規格設計 | 0/4 | 🔲 Pending |
| 2. AI Gateway 建置與整合驗證 | 0/4 | 🔲 Pending |
| 3. 安全強化、壓測與生產營運 | 0/3 | 🔲 Pending |
