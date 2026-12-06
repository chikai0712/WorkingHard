# 03 — GPU 重新規劃（GPU Re-planning & Resource Optimization）初始規格與設計草案

> 狀態：Phase 0 — 現況盤點與規劃目標（Draft v0.1）
> Planning 目錄：[CONTEXT.md](./.planning/CONTEXT.md) ｜ [ROADMAP.md](./.planning/ROADMAP.md) ｜ [STATE.md](./.planning/STATE.md)

---

## 1. 架構定位

本專案針對既有與未來採購的 GPU 算力進行**全面盤點、重新分池、精細切分與排程最佳化**，解決企業常見的「GPU 各自綁定在孤島伺服器、尖峰搶不到卡、離峰整體利用率低於 20%、推論與實驗互搶資源」等痛點，最大化算力投資報酬率（TCO / Utilization）。

### 涵蓋範圍

1. **現有 GPU 資產與利用率盤點（Inventory & Utilization Audit）**：
   - 盤點現有 GPU 型號（如 H100 / H200 / A100 / L40S / L4 / 4090 等）、數量、VRAM、互連方式（NVLink / PCIe）、所在機櫃/雲端區域與現有歸屬團隊。
   - 蒐集歷史 SM Utilization、VRAM Occupancy、功耗與閒置時段分布，識別「假滿載（佔著顯存但無計算）」與碎片化問題。
2. **GPU 資源池重新分層（Pool Re-architecture）**：
   - **Production Inference Pool**（高可用、獨佔整卡或硬體 MIG 隔離，保障 SLA）
   - **Shared / Batch / Dev Pool**（Time-Slicing / MPS / 動態排程，提高小模型、Embedding、開發測試密度）
   - **Training / Fine-tuning Burst Pool**（離峰可借用共享池算力，尖峰讓渡給生產推論）
3. **切分與排程技術落地（Partitioning & Scheduling）**：
   - NVIDIA MIG（硬體級算力與顯存隔離，適用 A100/H100/H200/B200）
   - Time-Slicing / MPS / HAMi（vGPU 顯存與算力切分，適用 L40S/L4/開發共享池）
   - 進階排程器（Kueue / Volcano / Run:ai）支援多團隊配額（Quota）、搶佔（Preemption）與彈性借用（Cohort Borrowing）。
4. **容量規劃與擴充決策（Capacity & TCO Modeling）**：
   - 依 `02-llm-planning` 的併發與模型清單反推所需 VRAM 與算力，建立「重分配現有卡 vs 補購新卡 vs 雲端彈性擴容」的 TCO 模型。

---

## 2. 參考架構圖

```mermaid
flowchart TB
    AUDIT["現有 GPU 資產與指標盤點<br/>(DCGM 利用率 / 顯存佔用 / 團隊歸屬)"] --> PLAN["GPU 重規劃與分池模型"]

    subgraph Pools["重規劃後的 GPU 資源池"]
        PROD["Production Inference Pool<br/>(整卡 TP/PP 或硬體 MIG 隔離)<br/>保障 TTFT / TPOT SLO"]
        SHARED["Shared / Embedding / Dev Pool<br/>(MIG / MPS / Time-Slicing / HAMi)<br/>高密度共享，避免閒置浪費"]
        BATCH["Batch / Eval / Fine-tune Pool<br/>(Kueue / Volcano 佇列排程)<br/>離峰自動借用閒置算力"]
    end

    PLAN --> PROD
    PLAN --> SHARED
    PLAN --> BATCH

    SCHED["統一排程與配額管理<br/>(Quota / Priority / Preemption)"] --> Pools
    Pools --> TELEM["DCGM + 利用率/TCO 儀表板<br/>回饋給 05-token-accounting"]
```

---

## 3. 技術選型清單（候選比較）

| 領域 | 候選方案 | 優勢 | 適用場景 / 備註 |
|------|---------|------|----------------|
| **硬體切分** | **NVIDIA MIG** | 硬體級故障與 QoS 隔離，互不干擾 | A100 / H100 / H200 / B200 生產環境小中型模型首選 |
| **軟體共享/切分** | **GPU Operator Time-Slicing** vs **MPS** vs **HAMi (vGPU)** | Time-Slicing 簡單但無顯存隔離；HAMi 支援精細顯存/算力限制與多卡型號 | L40S / L4 / 開發測試池高密度共享 |
| **K8s 進階排程** | **Kueue**（K8s SIG 官方）vs **Volcano** vs **NVIDIA Run:ai** | Kueue 輕量且原生整合 K8s；Volcano 擅長 Gang Scheduling；Run:ai 企業功能最全（商業授權） | 中小規模推論+批次優先評估 Kueue |
| **效能與監控** | **DCGM Exporter + Grafana** | 精準監控 SM Util、Memory Copy、Tensor Core、XID 錯誤與溫度 | 盤點與重規劃前後對比必備 |
| **雲端彈性** | On-Prem 基底 + 雲端 Spot/On-Demand GPU Burst（Karpenter / Cluster Autoscaler） | 避免為極端尖峰過度採購地端硬體 | 適合混合雲架構 |

---

## 4. 待決策項目（Open Decisions）

- [ ] **D1 — 現有 GPU 資產清單**：目前手上有哪幾款 GPU、幾張、分布於哪些機器（地端或雲端）？現行使用率與主要痛點是什麼？
- [ ] **D2 — 組織與團隊共用政策**：原本綁定給特定團隊的 GPU，在重規劃後是否允許納入統一共享池（以 Quota + 優先權保障，而非實體獨佔）？
- [ ] **D3 — 隔離等級需求**：生產推論是否強制使用整卡或硬體 MIG（不允許軟體 Time-Slicing），以確保延遲穩定？
- [ ] **D4 — 遷移窗口與降級方案**：現有跑在 GPU 上的服務如何無痛切換至重規劃後的新資源池？是否需要雙軌過渡期？
- [ ] **D5 — 未來 6–12 個月算力預算**：是否有新採購計畫或雲端 GPU 預算，需納入 TCO 比較（例如 H200 vs L40S vs 雲端按需）？

---

## 5. 跨專案介面定義

| 對接子專案 | 本專案提供什麼 | 需要對方提供什麼 |
|-----------|--------------|----------------|
| `01-ai-infrastructure` | GPU 節點 Label/Taint 規範、MIG Profile 與排程器需求 | GPU Operator、DCGM 監控底座、K8s 叢集維運支援 |
| `02-llm-planning` | 各模型池的可用卡型、MIG/TP 拓樸與容量上限 | 各模型 VRAM、KV Cache、TP 需求與預期併發 |
| `04-ai-gateway` | 資源池容量告警與超載訊號（可觸發 Overflow 至外部 API） | 實際流量尖離峰分布圖（供容量重算） |
| `05-token-accounting` | 單卡小時成本 / 折舊電費基線與資源池利用率報表 | 各部門/專案的實際用量佔比（供算力投資決策） |
