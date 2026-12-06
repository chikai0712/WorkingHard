# Roadmap: 02-llm-planning（LLM 規劃與建立）

## Overview

從需求畫像與模型選型開始，建立可量測、可擴展且符合效能 SLO 的企業級 LLM 推論服務集群。

---

## Phases

### Phase 0: 需求與模型選型定調 🔲
**Goal**: 釐清業務負載、自建與外接邊界、授權合規與 SLO 目標。
- [ ] 00-01: 確認 D1~D5 待決策項目（使用場景、資料分級、模型授權、SLO、微調需求）
- [ ] 00-02: 建立候選模型清單（Chat / Coding / Reasoning / Embedding / Reranker）
- [ ] 00-03: 搭配 `03-gpu-replanning` 現有硬體條件完成初版 VRAM 與併發試算

**Acceptance Criteria**:
- 產出經確認的 Model Tiering 清單與自建/外部 API 分流準則
- 每個 Tier 皆定義明確的 Context Length、TTFT、TPOT 與併發目標

---

### Phase 1: 推論架構與評測規格設計 🔲
**Goal**: 定案推論引擎、量化策略、部署模板與評測基準。
- [ ] 01-01: 選定主力推論引擎（vLLM / SGLang）與 Embedding 引擎
- [ ] 01-02: 設計多副本部署、Prefix Caching 與自動擴縮容策略
- [ ] 01-03: 建立壓測腳本（TTFT / TPOT / Throughput）與內部品質評測集（Eval）

**Acceptance Criteria**:
- 完成推論服務部署規格書（含資源請求、探針、啟動參數、Prometheus 指標）
- 具備可重現的壓測與品質驗證標準

---

### Phase 2: 推論服務建置與壓測驗證（MVP） 🔲
**Goal**: 在目標 GPU 環境部署首批自建模型並對接 `04-ai-gateway`。
- [ ] 02-01: 部署 Small/Fast Tier 與 General/Coding Tier 模型（Helm / K8s Manifest）
- [ ] 02-02: 部署 Embedding / Reranker 服務
- [ ] 02-03: 執行壓力測試與量化精度對比，確認達標 SLO
- [ ] 02-04: 完成與 `04-ai-gateway` 的模型註冊與端到端驗證（含正確回傳 `usage`）

**Acceptance Criteria**:
- 所有上線模型通過壓測並符合 TTFT / TPOT 目標
- 串流（Streaming）與非串流回應皆準確回傳 Token Usage 欄位

---

### Phase 3: 模型生命週期與營運治理 🔲
**Goal**: 建立模型升級、金絲雀切換、故障隔離與成本換算機制。
- [ ] 03-01: 建立新模型導入 Checklist（授權、安全掃描、Eval、壓測）
- [ ] 03-02: 建立模型版控與 Canary / Rollback Runbook
- [ ] 03-03: 提供自建模型每百萬 Token 成本基線給 `05-token-accounting`

---

## Progress

| Phase | 完成 | 狀態 |
|-------|------|------|
| 0. 需求與模型選型定調 | 0/3 | 🔲 Pending |
| 1. 推論架構與評測規格設計 | 0/3 | 🔲 Pending |
| 2. 推論服務建置與壓測驗證 | 0/4 | 🔲 Pending |
| 3. 模型生命週期與營運治理 | 0/3 | 🔲 Pending |
