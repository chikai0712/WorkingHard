# Context: 05-token-accounting（Token 計算與計費專案）

## 專案定位

建立高精準度、可稽核的 AI Token 計量與成本核算系統，支援多模型（外部商業 API 與自建 LLM）、多計費維度（Input / Output / Cached / Reasoning / Multimodal）、版本化費率卡、多租戶分帳（Showback / Chargeback）、預算告警與上游對帳。

## 範疇邊界（Scope Boundaries）

### In Scope
- Token Usage Event 接收、去重（Idempotency）與斷線/缺失補算（Tokenizer Fallback）
- 版本化費率卡（支援階梯價、快取折扣、批次折扣與自建 GPU 成本換算模型）
- 原始帳本與多維度彙總（Org / Dept / Team / Project / App / User / Model）
- 預算門檻通知、爆量異常偵測、回寫 `04-ai-gateway` 的配額狀態 API 與月底上游對帳

### Out of Scope（由其他子專案負責）
- 底層資料庫與訊息佇列基礎維運 → 屬 `01-ai-infrastructure`
- 模型推論部署與效能調優 → 屬 `02-llm-planning`
- GPU 硬體切分與排程最佳化 → 屬 `03-gpu-replanning`
- 實際 API 代理轉發、認證與請求層級攔截 → 屬 `04-ai-gateway`

## Forbidden Zones / 約束條件

- 金額計算嚴禁使用二進位浮點數（`float` / `double`），一律採用精確十進位（`Decimal` / `NUMERIC(18,8)`）或整數微美元
- 已入帳的歷史帳本記錄不可覆寫刪除（Append-only Ledger）；更正須以調整分錄（Adjustment Entry）留存稽核軌跡
- 計費系統預設不儲存使用者 Prompt / Completion 原文，僅保存計量與歸屬 Metadata

## 關聯文件

- 總覽：`10-AI-Platform/README.md`
- 初始規格草案：`10-AI-Platform/05-token-accounting/README.md`
