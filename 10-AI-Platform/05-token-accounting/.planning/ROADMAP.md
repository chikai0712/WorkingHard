# Roadmap: 05-token-accounting（Token 計算與計費專案）

## Overview

建立從 Token 採集、精準計價、多租戶分帳到預算預警與對帳的完整 AI FinOps 計量系統。

---

## Phases

### Phase 0: 計量口徑與計費模型 🔲
**Goal**: 定義清楚計量規則、金額精準度標準、歸屬維度與自建/外部費率口徑。
- [ ] 00-01: 確認 D1~D5 待決策項目（內部 Showback vs 對外計費、預扣 vs 事後實算、自建 GPU 折算公式、留存年限、告警通道）
- [ ] 00-02: 與 `04-ai-gateway` 共同定稿 Usage Event Schema v1.0（含多模態與串流斷線標記）
- [ ] 00-03: 定義第一批納管模型的費率卡規格（含 Cached Token、Reasoning Token、長上下文階梯價）

**Acceptance Criteria**:
- 計量公式、精度規則（Decimal/micro-USD）與租戶歸屬層級定案
- 明確定義上游對帳誤差容忍門檻（例如 `< 1%`）

---

### Phase 1: 資料模型與核心架構設計 🔲
**Goal**: 完成帳本 Schema、費率版本表、補算引擎與預算告警 API 規格設計。
- [ ] 01-01: 設計 Append-only Usage Ledger 與彙總表 Schema（Postgres / TimescaleDB）
- [ ] 01-02: 設計版本化費率卡（`effective_from` / `effective_to`）與重算機制
- [ ] 01-03: 設計 Streaming 斷線 / 無 `usage` 回應的 Tokenizer 補算邏輯與測試案例
- [ ] 01-04: 設計預算查詢 / 超限回調（對接 `04-ai-gateway`）與報表查詢 API

**Acceptance Criteria**:
- 資料庫 Schema、API Contract 與單元測試用例（涵蓋去重、階梯價、快取折扣、精度）完備

---

### Phase 2: 計量核心與分帳報表建置（MVP） 🔲
**Goal**: 實作可運行的 Token 計量管線、計費引擎與初版 FinOps 報表。
- [ ] 02-01: 實作 Event Ingestion Worker（冪等去重 + Tokenizer Fallback）
- [ ] 02-02: 實作 Pricing Engine（支援版本化費率卡與精確十進位計算）並通過完整單元測試
- [ ] 02-03: 串接 `04-ai-gateway` 進行端到端測試（含一般、串流、Cached、失敗請求）
- [ ] 02-04: 產出多維度成本報表（按部門/專案/模型/日期）與 CSV 匯出

**Acceptance Criteria**:
- 重複送入相同 `request_id` 不會重複計費
- 模擬 10,000 筆混合請求的計算結果與手工預期值誤差為 0

---

### Phase 3: 預算熔斷、異常偵測與上游對帳 🔲
**Goal**: 建立主動止血與財務級對帳能力。
- [ ] 03-01: 實作預算 50%/80%/100% 通知與 `04-ai-gateway` 超額限流/降級閉環
- [ ] 03-02: 實作爆量異常偵測（防 Agent 迴圈燒費）
- [ ] 03-03: 實作月底上游帳單匯入與差異對帳報告（Reconciliation Report）

---

## Progress

| Phase | 完成 | 狀態 |
|-------|------|------|
| 0. 計量口徑與計費模型 | 0/3 | 🔲 Pending |
| 1. 資料模型與核心架構設計 | 0/4 | 🔲 Pending |
| 2. 計量核心與分帳報表建置 | 0/4 | 🔲 Pending |
| 3. 預算熔斷、異常偵測與上游對帳 | 0/3 | 🔲 Pending |
