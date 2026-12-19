# 01 — CTO 治理、契約先行、冪等與 FinOps

## 核心原則

1. **進場順序（穩地基、打通生態、控住風險）**
   - 以業務營運結構與營收痛點為中心向外發散，對齊研發路線與商業目標。
   - 同步體檢基礎設施穩定度與資安底座，避免在脆弱地基上疊加新業務。
2. **AI 時代的研發邊界治理**
   - AI 顯著加速單點寫碼，真正的瓶頸轉移到**跨團隊介面與資料邊界**。
   - 透過 **契約先行（Contract-First）**、**防腐層（Anti-Corruption Layer, ACL）＋ 限流**、**自動化相容性與冪等測試（`idempotency_key`）** 防止局部改動引發連鎖雪崩。
3. **FinOps 成本與治理**
   - 強制資源標籤（Showback / Chargeback）歸戶雲端、CDN、AI Token 支出。
   - 集中採購議價、Multi-CDN 權重偏置與 AI 多模型分級路由控制單位成本。

## 範本清單

- [`adr/ADR-001-low-impact-integration.md`](./adr/ADR-001-low-impact-integration.md)：低衝擊整合與防腐層架構決策紀錄
- [`contracts/group-member-api.openapi.yaml`](./contracts/group-member-api.openapi.yaml)：Contract-First OpenAPI 3.1 契約（含 `Idempotency-Key` 與 ACL 錯誤碼）
- [`idempotency/idempotency_middleware.py`](./idempotency/idempotency_middleware.py)：可執行的冪等中介層範本（Payload Hash 校驗＋併發鎖＋TTL）
- [`idempotency/test_idempotency.py`](./idempotency/test_idempotency.py)：冪等與併發衝突單元測試
- [`finops/tagging-policy.yaml`](./finops/tagging-policy.yaml)：雲端 / CDN / AI Token Showback 強制標籤規範
- [`finops/cost-allocation-rules.json`](./finops/cost-allocation-rules.json)：Multi-CDN 權重偏置與 AI 多模型路由成本規則
