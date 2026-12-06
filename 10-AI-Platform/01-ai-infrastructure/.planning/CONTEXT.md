# Context: 01-ai-infrastructure（AI 基礎建設）

## 專案定位

建立企業級 AI 平台的底層基礎設施規格、IaC 模組與維運基線，涵蓋運算編排、網路隔離、模型儲存、GPU 驅動管理、可觀測性與資安治理。

## 範疇邊界（Scope Boundaries）

### In Scope
- AI 平台環境拓樸（On-Prem / Cloud / Hybrid）與 Kubernetes / 節點池架構
- NVIDIA GPU Operator、DCGM Exporter、監控告警與日誌收集基線
- 模型權重儲存與快取架構、私有 Registry 與安全掃描策略
- IaC（Terraform / Helm / GitOps）模板與環境部署 Runbook

### Out of Scope（由其他子專案負責）
- 單純的模型選型、量化與推論引擎調參 → 屬 `02-llm-planning`
- GPU 資產重盤點、切分策略與多團隊排程配額 → 屬 `03-gpu-replanning`
- AI API 路由、Virtual Key 與 Guardrails → 屬 `04-ai-gateway`
- Token 計量口徑、費率卡與帳務報表 → 屬 `05-token-accounting`

## Forbidden Zones / 約束條件

- 不得將任何 API Key、雲端憑證、私鑰或內部真實 IP/機敏拓樸明文寫入 Git 檔案
- 任何真實環境的 Terraform apply / 叢集變更必須先經過規格確認與 Plan 審核

## 關聯文件

- 總覽：`10-AI-Platform/README.md`
- 初始規格草案：`10-AI-Platform/01-ai-infrastructure/README.md`
