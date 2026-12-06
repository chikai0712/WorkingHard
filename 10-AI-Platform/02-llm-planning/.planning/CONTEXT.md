# Context: 02-llm-planning（LLM 規劃與建立）

## 專案定位

建立企業內部大型語言模型（LLM）與 Embedding/Reranker 服務的選型規範、推論部署架構、量化與效能基準、以及模型上下線生命週期管理流程。

## 範疇邊界（Scope Boundaries）

### In Scope
- 業務場景盤點與模型分級目錄（Fast / General / Coding / Reasoning / Embedding）
- 推論引擎（vLLM / SGLang / TRT-LLM / TEI）部署規格與調優參數
- 量化方案驗證、VRAM 與併發容量試算、TTFT / TPOT 壓測基準
- 模型品質評測（Eval）、版控、金絲雀發布與回滾 SOP

### Out of Scope（由其他子專案負責）
- 底層 K8s / 網路 / 儲存 / GPU Operator 建置 → 屬 `01-ai-infrastructure`
- 跨團隊 GPU 資產盤點、切分與整體叢集排程重規劃 → 屬 `03-gpu-replanning`
- 對外/對內統一 API Gateway、租戶 Key 與 Guardrails → 屬 `04-ai-gateway`
- 跨租戶 Token 帳務統計、費率卡與帳單報表 → 屬 `05-token-accounting`

## Forbidden Zones / 約束條件

- 未經授權合規審查與安全掃描的模型權重不得部署至生產環境
- 推論端點不得直接裸露給終端使用者，所有正式流量須經 `04-ai-gateway` 納管

## 關聯文件

- 總覽：`10-AI-Platform/README.md`
- 初始規格草案：`10-AI-Platform/02-llm-planning/README.md`
