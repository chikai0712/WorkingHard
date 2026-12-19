# ADR-001: 跨事業體低衝擊整合、契約先行與防腐層治理

- **Status**: Accepted
- **Date**: 2026-12-19
- **Decision Makers**: Architecture Review Board, Platform Architecture, Security Architecture

## Context

集團旗下擁有多個獨立演進且穩定貢獻營收的核心系統（遊戲事業體、點數錢包事業體、票務娛樂事業體）。隨著 AI 輔助開發導入，單點功能產出變快，但跨系統耦合、直接跨庫查詢與無版本控制的 API 變更已成為系統穩定度最大風險。

## Decision

1. **不砍掉賺錢的舊核心**：禁止以大爆炸式重寫取代既有穩定交易系統；改採 CDC 事件串流與防腐層（ACL）漸進整合。
2. **契約先行（Contract-First）**：所有跨邊界 API（OpenAPI / Protobuf）與事件（Avro / JSON Schema）必須先通過靜態相容性檢查（Spectral / oasdiff / `buf breaking` / Schema Registry）方可實作。
3. **防腐層與限流（ACL + Rate Limiting）**：新平台不直接依賴舊核心內部資料表結構；所有回源請求必須經過防腐層轉換、限流與獨立斷路器保護。
4. **強制冪等設計（`idempotency_key`）**：所有寫入型與金流／點數相關 API 必須要求 `Idempotency-Key`，並以請求 Payload 指紋校驗防止鍵值誤用。

## Consequences

- **Positive**: 保護既有營收核心效能；跨團隊介面變更可在 PR 階段 15 分鐘內攔截；支援安全重試與灰階發布。
- **Trade-offs**: 初期需投入建置 Schema Registry、契約閘門與 ACL 轉譯層，對純內部快速原型增加少量流程成本。
