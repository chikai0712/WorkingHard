# Context: 04-ai-gateway（AI Gateway 建置）

## 專案定位

建置企業級統一 AI Gateway，收攏所有對自建 LLM 與外部商業模型 API 的呼叫流量，提供統一 OpenAI 相容介面、多模型路由與容錯、Virtual Key 租戶治理、RPM/TPM 限流、安全 Guardrails，並將每筆請求的精準 Usage 事件輸出給 `05-token-accounting`。

## 範疇邊界（Scope Boundaries）

### In Scope
- AI Gateway 選型評估、高可用部署架構（含 Redis / DB 依賴）
- 模型別名（Logical Model Alias）、路由、重試、熔斷與 Fallback 策略
- Virtual Key / 租戶階層（Org / Team / Project / App）與 RPM / TPM / 預算策略整合
- PII / Secret Guardrails 設計、審計日誌與 Usage Event 輸出規格

### Out of Scope（由其他子專案負責）
- 底層 K8s / Ingress / Secret 基礎平台維運 → 屬 `01-ai-infrastructure`
- 自建 LLM 推論引擎建置與模型量化調優 → 屬 `02-llm-planning`
- GPU 切分與叢集排程重規劃 → 屬 `03-gpu-replanning`
- 複雜費率版本管理、分帳報表、對帳與帳務分析引擎 → 屬 `05-token-accounting`

## Forbidden Zones / 約束條件

- 禁止任何業務系統繞過 AI Gateway 直接持有上游商業 API Master Key（除經核准的 Break-Glass 例外）
- 上游 Provider API Key 必須透過 Secret Manager 管理，不得明文存入程式碼或設定檔
- 串流（SSE Streaming）情境下仍須確保能正確擷取或計算 Usage，不得漏計

## 關聯文件

- 總覽：`10-AI-Platform/README.md`
- 初始規格草案：`10-AI-Platform/04-ai-gateway/README.md`
