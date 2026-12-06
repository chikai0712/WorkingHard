# Roadmap: 01-ai-infrastructure（AI 基礎建設）

## Overview

建立可重複部署、可觀測且符合安全隔離的 AI 平台底層基礎設施，支撐 LLM 推論、GPU 排程、AI Gateway 與 Token 計費系統。

---

## Phases

### Phase 0: 需求與架構定調 🔲
**Goal**: 確認部署環境（On-Prem / Cloud / Hybrid）、網路合規與基礎設施技術棧。
- [ ] 00-01: 確認 D1~D5 待決策項目（落點、K8s 平台、網路隔離、Model Registry、HA 等級）
- [ ] 00-02: 盤點現有基礎設施資源（機房伺服器 / 雲端帳號 / 網路與儲存現況）
- [ ] 00-03: 產出基礎設施技術棧定案書與責任分工矩陣

**Acceptance Criteria**:
- D1~D5 全部有明確拍板結論並記錄於 `CONTEXT.md`
- 明確列出目標環境拓樸與最小可行建置規格

---

### Phase 1: 基礎設施規格與架構設計 🔲
**Goal**: 完成網路、儲存、K8s 節點池、GPU Operator、可觀測性與資安設計規格。
- [ ] 01-01: 設計叢集拓樸與 Namespace / RBAC / NetworkPolicy 隔離模型
- [ ] 01-02: 設計模型儲存與快取架構（Object Storage + NVMe Cache / Registry）
- [ ] 01-03: 設計可觀測性方案（DCGM + Prometheus + Grafana + Log/Trace）
- [ ] 01-04: 設計 Secret 管理與供應鏈安全檢查基線

**Acceptance Criteria**:
- 架構設計文件涵蓋運算、網路、儲存、監控、安全五大面向
- 跨專案對接介面（02/03/04/05）皆已定義清楚

---

### Phase 2: IaC 與基礎環境建置（MVP） 🔲
**Goal**: 透過 IaC 建立可驗證的基礎設施環境（Dev / Staging）。
- [ ] 02-01: 撰寫 Terraform / Helm / GitOps 基礎模組
- [ ] 02-02: 部署 NVIDIA GPU Operator 與 DCGM Exporter 並驗證 GPU 可用性
- [ ] 02-03: 建置模型儲存與私有 Registry 驗證模型拉取流程
- [ ] 02-04: 建置基礎 Grafana 儀表板（節點 + GPU 溫度/顯存/利用率）

**Acceptance Criteria**:
- 測試 Pod 可正常調度 GPU 並於監控面板回報 DCGM 指標
- 所有基礎元件皆由宣告式設定管理，可重複部署

---

### Phase 3: 生產就緒與維運手冊 🔲
**Goal**: 補齊高可用、備份復原、資安加固與維運 Runbook。
- [ ] 03-01: 完成網路隔離、Secret 輪替與映像掃描驗證
- [ ] 03-02: 建立節點故障切換與儲存備份復原 Runbook
- [ ] 03-03: 通過與 `02`/`03`/`04`/`05` 的端到端整合驗收

---

## Progress

| Phase | 完成 | 狀態 |
|-------|------|------|
| 0. 需求與架構定調 | 0/3 | 🔲 Pending |
| 1. 基礎設施規格與架構設計 | 0/4 | 🔲 Pending |
| 2. IaC 與基礎環境建置 | 0/4 | 🔲 Pending |
| 3. 生產就緒與維運手冊 | 0/3 | 🔲 Pending |
