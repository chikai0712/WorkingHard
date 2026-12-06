# Context: 03-gpu-replanning（GPU 重新規劃）

## 專案定位

盤點現有 GPU 算力資產與使用瓶頸，重新設計 GPU 資源分池、切分策略（MIG / MPS / Time-Slicing / HAMi）、多團隊排程配額與未來擴容 TCO 模型，提升整體算力利用率並保障生產推論 SLA。

## 範疇邊界（Scope Boundaries）

### In Scope
- 現有 GPU 資產盤點表與利用率基線分析（SM / VRAM / 閒置時段 / 碎片化）
- GPU 資源分池設計（Production / Shared / Batch-Dev）與 Node Label/Taint 策略
- MIG Profile 設計、軟體切分方案評估、Kueue/Volcano 排程與配額設計
- 算力重分配遷移計畫與未來 6–12 個月 GPU 容量與 TCO 規劃

### Out of Scope（由其他子專案負責）
- 基礎 K8s 叢集、網路、儲存與 GPU Operator 安裝維運 → 屬 `01-ai-infrastructure`
- LLM 模型選型、推論參數調優與品質評測 → 屬 `02-llm-planning`
- API 統一入口、路由與限流 → 屬 `04-ai-gateway`
- API Token 計量、費率卡與帳務系統 → 屬 `05-token-accounting`

## Forbidden Zones / 約束條件

- 變更既有生產 GPU 節點的 MIG 模式或重啟驅動前，必須先完成服務遷移與維護窗口核准
- 不得在未記錄資產清單與現行服務依賴前直接回收團隊 GPU

## 關聯文件

- 總覽：`10-AI-Platform/README.md`
- 初始規格草案：`10-AI-Platform/03-gpu-replanning/README.md`
