# 集團 AI 平台與研發升級整合藍圖（CTO Master Blueprint）

> 版本：v1.0（Draft for Executive Alignment）  
> 建立日期：2026-12-03  
> 適用背景：千人級泛娛樂與數位平台集團（~500 位研發工程師、5 大研發部門、自建 IDC 算力中心從零籌建、AI 四線並進草創期、同步推動零信任資安與日韓/東南亞出海）  
> 對應專案群：[10-AI-Platform/README.md](./README.md)

---

## 1. Executive Summary：CTO 核心戰略命題

當一個擁有 **~500 位工程師**、堅持**不靠加班文化撐產能**的成熟遊戲與泛娛樂集團，同時推進：
1. **長青業務高可用維運**（高併發博弈/休閒遊戲、點數與金流平台、影視與媒體生態）
2. **海外市場擴張**（日韓、東南亞多區部署與在地合規）
3. **集團 AI 四線並進**（① 算力中心從零籌建、② 對內共用平台、③ 各部門導入、④ 對外自有 AI 產品）
4. **全面資安與工程現代化**（零信任 ZTA、IAM/SSO、DevSecOps、內部開發者平台 IDP）

最大的風險不是「模型選錯」，而是**四線並進導致架構分裂、GPU 硬體買錯規格、跨 BU 資料授權卡關、以及系統蓋完後 7×24 維運團隊接不住**。

### 核心架構原則（Four Guiding Principles）

1. **先控制面，後算力面**：在機房 GPU 硬體完全到位前，先上線 **AI Gateway + Token 計量（FinOps）**，立刻收攏外部 API 流量並量出真實負載畫像，用數據反推硬體採購與分池配比。
2. **必經路徑治理（Mandatory Path Enforcement）**：權限（OIDC/Virtual Key）、資料分級遮罩（L1/L2/L3）、稽核日誌與預算限流**強制落地於 Gateway 必經路徑**，防火牆封鎖業務系統繞道直連外部模型 API。
3. **與資安及平台工程合流，不另立山頭**：AI 平台直接對接新任資安主管的 **IAM/SSO、ZTA、SOC**，並納進 **IDP（內部開發者平台）** 提供自助服務，讓 500 位工程師（C#/Unity/WEB）開箱即用。
4. **Day-1 面向維運交接（Ops-Ready by Design）**：所有元件採用宣告式 IaC（Terraform/Helm/GitOps）與統一監控（Prometheus + DCGM + Grafana），交付第一天即附帶分級告警與 7×24 NOC / SRE 故障復原 Runbook。

---

## 2. 目標企業級六層架構（Target Enterprise Architecture）

```mermaid
flowchart TB
    subgraph L1["Layer 1 — 集團業務與 500 人研發消費層"]
        BU_GAME["3 個遊戲開發部<br/>(C# / Unity / 智慧 NPC / 企劃與美術輔助)"]
        BU_WEB["WEB 與金流電商部<br/>(發行平台 / GASH 金流 / 客服 / 對外 AI 產品)"]
        BU_IDP["技術發展部 & IDP<br/>(AI Coding / 測試自動化 / RAG 知識庫)"]
        BU_BI["數據與 BI 團隊<br/>(SQL / Tableau / Looker / A/B Test)"]
    end

    subgraph L2["Layer 2 — 必經路徑控制面與零信任治理 (04-ai-gateway)"]
        AUTH["認證與權限閘門<br/>(企業 OIDC/SSO + Virtual Key + 模型白名單)"]
        POLICY["資料分級與 Guardrails<br/>(L1/L2/L3 路由強制 + PII/密鑰遮罩 + 稽核)"]
        ROUTER["智慧路由與容錯核心<br/>(模型別名 / 延遲與成本路由 / Failover / Redis 快取)"]
    end

    subgraph L3["Layer 3 — Token 計量與跨 BU FinOps (05-token-accounting)"]
        INGEST["非同步計量管線<br/>(Redis Streams/Kafka + request_id 冪等 + 斷線補算)"]
        LEDGER["版本化費率與帳本<br/>(外部 API 帳單 + 地端 GPU 折算 / 5 維度拆帳)"]
        BUDGET["預算與異常熔斷<br/>(50%/80%/100% 預警 / 自動降級 / 防迴圈燒費)"]
    end

    subgraph L4["Layer 4 — 模型與推論服務層 (02-llm-planning)"]
        M_FAST["Fast / Small Pool<br/>(7B-14B FP8/AWQ / 低延遲高頻任務)"]
        M_MAIN["General / Coding Pool<br/>(32B-72B / MoE / Prefix Caching / TP)"]
        M_EMB["Embedding & Reranker Pool<br/>(RAG 檢索專用 / 與生成模型隔離)"]
        M_EXT["外部商業 LLM API<br/>(Azure OpenAI / OpenAI / Anthropic / Gemini)"]
    end

    subgraph L5["Layer 5 — 地端自建算力中心與 GPU 資源池 (01 + 03)"]
        K8S["AI Kubernetes 叢集 (RKE2 / kubeadm)<br/>(NVIDIA GPU Operator + Kueue 多團隊配額與搶佔)"]
        POOLS["GPU 分池拓樸<br/>(Production 整卡/MIG ｜ Shared 共享池 ｜ Batch 離峰借用)"]
        IDC["自建 IDC 算力機房<br/>(GPU 機櫃 / NVLink-RoCE / MinIO+NVMe 模型快取)"]
    end

    subgraph L6["Layer 6 — 橫向安全、維運交接與海外雲端擴張"]
        SEC["資安處 (ZTA / PAM / SOC / ISO 27001)<br/>接收必經路徑稽核與合規驗證"]
        OPS["平台工程 SRE + 7x24 輪班 NOC<br/>(Prometheus / DCGM / Grafana / Runbook / On-call)"]
        OVERSEAS["海外擴張雲端節點 (日韓 / 東南亞)<br/>(AWS / GCP 多區 K8s + CDN + 當地個資合規)"]
    end

    L1 --> AUTH --> POLICY --> ROUTER
    ROUTER -->|"L3 機密 / 主力高頻"| M_FAST
    ROUTER -->|"L3 機密 / 研發主力"| M_MAIN
    ROUTER --> M_EMB
    ROUTER -->|"L1 公開 / L2 脫敏 / 尖峰溢流"| M_EXT
    ROUTER -.->|"Usage Event"| INGEST --> LEDGER --> BUDGET
    BUDGET -.->|"超額降級 / 限流"| AUTH
    M_FAST --> K8S
    M_MAIN --> K8S
    M_EMB --> K8S
    K8S --> POOLS --> IDC
    POLICY -.->|"Audit / Alert"| SEC
    L5 --> OPS
    L2 --> OPS
    L1 -.->|"海外玩家低延遲服務"| OVERSEAS
    OPS -.->|"統一 Terraform / GitOps"| OVERSEAS
```

---

## 3. 端到端請求與治理生命週期（Critical Path Flow）

以下呈現一筆內部遊戲或研發請求如何經過「認證 → 資料分級遮罩 → 智慧路由 → 推論 → 非同步計量 → 安全稽核」完整閉環：

```mermaid
sequenceDiagram
    autonumber
    participant App as 業務服務 / 開發者 (C#/Unity/WEB/IDE)
    participant GW as AI Gateway (LiteLLM + Policy)
    participant Sec as PII Guardrail / OIDC
    participant VLLM as 地端 vLLM (GPU K8s)
    participant Ext as 外部商業 LLM API
    participant Fin as Token Accounting (FinOps)
    participant SOC as SOC / Grafana

    App->>GW: POST /v1/chat/completions (Virtual Key + Feature Tag)
    GW->>Sec: 驗證 Key / OIDC 身分、模型白名單與預算狀態
    Sec-->>GW: 通過 (附帶 BU / Team / Feature / Data-Tier 標籤)
    GW->>Sec: 掃描敏感資訊 (個資/金流/密鑰)

    alt 資料等級 L3 (機密：金流/玩家個資/核心原始碼)
        GW->>VLLM: 強制路由至地端 vLLM (永不出機房)
        VLLM-->>GW: Streaming Token + Usage (含 Cached Tokens)
    else 資料等級 L1/L2 (一般或已自動遮罩脫敏)
        GW->>VLLM: 優先依成本/延遲路由地端或外部模型
        alt 主端點超載或故障 (5xx / Timeout)
            GW->>Ext: 自動 Failover 至備援商業供應商
            Ext-->>GW: Streaming Token + Usage
        end
    end

    GW-->>App: 統一 OpenAI 相容回應 (附帶 X-Request-Id)
    GW--)Fin: 非同步發送 Usage Event (request_id 冪等)
    GW--)SOC: 非同步發送結構化稽核日誌 (無明文敏感內容)
    Fin->>Fin: 計算外部實價 / 地端折算成本並累計 BU 預算
    opt 觸發 80%/100% 預算門檻或異常爆量
        Fin--)GW: 回寫配額策略 (通知告警 / 自動降級模型 / 硬熔斷)
    end
```

---

## 4. 五大核心模組的具體落地做法

### 做法一：AI 基礎建設與算力機房底座（對應 `01-ai-infrastructure`）

目標是打通「地端機房新硬體」與「既有 SRE / 7×24 NOC 維運體系」的斷層。

| 層面 | 具體做法 | 關鍵決策與避坑點 |
|---|---|---|
| **K8s 叢集架構** | 採用 **RKE2** 或 **kubeadm** 建置獨立 AI 叢集，切分 3 類 Node Pool：`control-plane`、`platform-cpu`（Gateway/FinOps/Redis/DB）、`gpu-inference`。 | 不要把 AI GPU 節點硬塞進既有遊戲業務 K8s 叢集，避免驅動升級、CUDA 依賴或顯存故障波及線上遊戲。 |
| **GPU 軟體棧** | 全面透過 **NVIDIA GPU Operator** 統一管理 Driver、Container Toolkit、Device Plugin、MIG Manager 與 **DCGM Exporter**。 | 禁止手動 SSH 到機器各自裝 CUDA/Driver，確保節點重灌可 100% 自動化重建。 |
| **模型儲存與冷啟動** | 內部建置 **MinIO / S3 作為 Private Model Registry**，搭配每個 GPU 節點的 **本地高速 NVMe PVC / DaemonSet 預熱快取**。 | 70B 模型權重高達 40GB–140GB；若直接從網路 NFS 每次重啟拉權重，故障恢復（MTTR）會拖到 15 分鐘以上，無法符合高可用要求。 |
| **網路隔離** | 機房內切分：業務網段（進 Gateway）、管理/監控網段、GPU 節點間高速網路（RDMA/RoCE 或 25G/100G 獨立 VLAN）；對外商業 API 僅允許 **AI Gateway 專屬 Egress Proxy** 放行。 | 防火牆預設封鎖所有研發/業務網段直連 `api.openai.com` / `api.anthropic.com` 等端點，徹底根除影子 AI（Shadow AI）。 |
| **維運交接（SRE + NOC）** | 指標進既有 **Prometheus + Grafana**；依嚴重度切分：P1（掉卡/XID 錯誤/Gateway 5xx 飆升/全部端點不可用）派 7×24 NOC 依 Runbook 處置；P2（KV Cache 逼近上限/TTFT 惡化）派 SRE/平台團隊。 | 每個元件交付必須通過「**拔線/殺 Pod 演練**」，證明 7×24 輪班工程師只看 Runbook 也能在 10 分鐘內止血或切至外部備援。 |

---

### 做法二：GPU 資源池化與硬體採購規劃（對應 `03-gpu-replanning`）

針對 JD 明確指出「**硬體尚未到位前先定架構**」與「**集中調度而非各自使用**」，建議採用三步驟：

#### 1. 硬體採購前的負載驗證與規格分層（避免 CapEx 浪費）
- **不要只買單一卡型**：
  - **高吞吐推論主力 / 32B–72B / 長上下文 / 少量微調**：優先評估 **H200 / H100 (NVLink 8-GPU 節點)**（高 HBM 頻寬直接決定 TPOT 生成速度）。
  - **高性價比中小模型 / 7B–32B FP8 / Embedding / 多模態輔助**：評估 **L40S / RTX PRO 伺服器**（PCIe 即可，單位推論成本遠低於訓練旗艦卡）。
- **硬體商大量驗收（Burn-in Checklist）**：上線前強制執行 48–72 小時壓測，驗證項目包含：GPU 滿載溫度與降頻、NVLink / InfiniBand / RoCE `nccl-tests` 實測頻寬、HBM ECC/XID 錯誤為 0、機櫃雙迴路供電與散熱餘量、備品更換 SLA（例如 NBD / 4 小時換件）。

#### 2. GPU 資源三池切分模型

| 資源池 | 服務對象 | 隔離方式 | 調度策略（Kueue） |
|---|---|---|---|
| **Pool A：Production Inference** | 遊戲智慧 NPC、線上客服、全公司主力 AI Coding | 整卡（TP=2/4）或硬體 **MIG** 嚴格隔離 | 最高優先權、不允許被搶佔、保留 20% 突發緩衝 |
| **Pool B：Shared / Embedding / Staging** | Embedding/Reranker、小型分類模型、部門 POC、測試環境 | **MIG** 或 **HAMi (vGPU)** 顯存/算力切分 | 按 BU/Team 設定 Namespace Quota，提升卡密度至 60%+ |
| **Pool C：Batch / Eval / Fine-tuning** | 離線資料清洗、模型品質評測、LoRA 微調、美術批次生成 | 佇列型批次任務（Job） | 低優先權 Cohort Borrowing——**離峰自動借用閒置卡，尖峰秒級搶佔歸還給 Pool A** |

---

### 做法三：LLM 模型分級與 vLLM 推論落地（對應 `02-llm-planning`）

建立**邏輯模型別名（Logical Alias）**，讓內部 C# / Unity / WEB 應用呼叫的是「能力等級」而非綁死特定模型版本，未來換模型完全零改碼：

| 邏輯別名 | 目標定位 | 典型部署方式 | 效能 SLO 建議 |
|---|---|---|---|
| `corp-fast` | 分類、翻譯、摘要、企劃初稿、簡易客服 | 地端 vLLM（7B–14B FP8/AWQ，MIG 或單卡高併發） | TTFT < 0.5s，TPOT > 60 tok/s |
| `corp-general` / `corp-coding` | 500 人研發輔助、內部 RAG 問答、多語系內容生成 | 地端 vLLM（32B–72B / MoE，TP=2/4，FP8） | TTFT < 1.5s，TPOT > 35 tok/s |
| `corp-npc-realtime` | 遊戲內即時智慧 NPC（強角色設定、固定世界觀） | 地端 vLLM + **Automatic Prefix Caching**（快取角色與世界觀 Prompt） | TTFT < 0.4s，P99 穩定不抖動 |
| `corp-reasoning` | 複雜架構分析、跨語系策略研究、困難除錯 | 外部旗艦商業 API（Azure OpenAI / Claude / Gemini）或地端大推理模型 | 依任務容忍 3–10s，嚴控預算 |
| `corp-embed` / `corp-rerank` | 集團知識庫、客服與遊戲規則 RAG 檢索 | 獨立 TEI / vLLM Embedding 池（與生成模型分開） | P95 < 100ms |

**vLLM 生產調優必做 4 件事**：
1. **開啟 Automatic Prefix Caching（APC）**：系統提示詞、遊戲世界觀、公司 SOP 前綴重複率極高，APC 可將 TTFT 降低 40%–70%。
2. **搭配 KV-Cache-Aware Router**（如 vLLM Production Stack / `llm-d`）：讓相同會話或相同前綴的請求優先打到已有快取的副本，而非盲目 Round-Robin。
3. **量化必走回歸評測（Eval Gate）**：任何模型從 BF16 降到 FP8 / AWQ 前，必須通過內部「中文/日文/遊戲術語/Tool Calling/程式碼」黃金測試集，確認品質退化在門檻內才放行。
4. **強制回傳 `stream_options: {"include_usage": true}`**：確保串流回應末段準確帶出 Token 統計給 Gateway 與 FinOps。

---

### 做法四：必經路徑 AI Gateway 與零信任治理（對應 `04-ai-gateway`）

#### 推薦分階段技術選型
- **Phase 1（0–90 天快速落地）**：**LiteLLM Proxy（多副本 HA）+ Redis（限流與語意/精確快取）+ PostgreSQL（Key/租戶/路由設定）**。
  - 理由：開箱即支援 100+ 供應商統一 OpenAI 介面、Virtual Key、Failover、Retry、Cache、Callback，且 JD 已明確點名 LiteLLM，最能在草創期快速收攏四條 AI 專案線。
- **Phase 2（高併發擴容演進）**：若未來遊戲線上玩家（如數萬併發智慧 NPC）直打推論，可在 LiteLLM 前端或獨立高頻路徑引入 **Envoy AI Gateway / Go 高併發代理** 承載極低延遲流量，管理面與策略仍維持統一。

#### 與資安主管共同落地的「三級資料分級路由」

| 資料等級 | 涵蓋範例 | 允許路徑 | Gateway 強制動作 |
|---|---|---|---|
| **L1（公開/非機密）** | 公開行銷文案、海外競品摘要、一般技術查詢 | 地端 vLLM 或外部商業 API 皆可 | 記錄 Metadata + Token 稽核 |
| **L2（內部一般/含可脫敏個資）** | 客服對話整理、內部會議紀錄、營運報表解讀 | 優先地端；若須送外部商業 API（企業零保留條款），**必經 PII/密鑰自動遮罩** | Gateway 內掛 Microsoft Presidio + 自訂 Regex（身分證、帳號、金流單號、內部 Token/IP）自動脫敏，異常即阻斷並送告警至 **SOC** |
| **L3（高度機密）** | 博弈核心機率/RTP 程式碼、GASH 金流交易、玩家原始個資、未公開遊戲企劃 | **嚴禁離開自建機房，強制硬路由至地端 vLLM** | 若請求標記 L3 卻指定外部模型，Gateway 直接拒絕（HTTP 403）並觸發資安稽核事件 |

> **與 IDP 結合**：500 位工程師不需人工發信申請 API Key——直接透過 **IDP（內部開發者平台）** 以企業 **SSO（OIDC）** 登入，選取所屬 `BU / Team / Feature` 與資料等級，即可自助核發受配額與模型白名單管控的 Virtual Key。

---

### 做法五：Token 精準計算與跨 BU FinOps 分帳（對應 `05-token-accounting`）

解決經營層最在乎的痛點：「**AI 投資到底花在誰身上、值不值得？**」

#### 1. 強制五維度成本歸屬（Attribution Tags）
每一把 Virtual Key 發行時強制綁定不可篡改的 Metadata：
`bu`（遊戲/金流/影視/集團）→ `team`（如遊戲開發二部）→ `feature`（如 `npc-chat`、`qa-autotest`、`cs-rag`）→ `env`（`prod`/`staging`/`dev`）→ `model`（實際模型與是否自建）。

#### 2. 精準計量與記帳口徑
- **完整計費維度**：分別記錄 `input_tokens`、`cached_input_tokens`、`output_tokens`、`reasoning_tokens`、`embedding_tokens`。
- **串流斷線補算**：若用戶端在 SSE 串流中途斷線導致上游未回傳 `usage`，由非同步 Worker 依已送出內容以對應 Tokenizer 補算並標記 `estimated`。
- **防重複與財務精度**：以 `request_id` 做唯一鍵冪等去重；帳本採 **Append-only（不可覆寫）**，金額嚴禁浮點數，一律使用 `NUMERIC(18,8)` 或整數微美元（micro-USD）。
- **版本化費率卡**：所有外部商業 API 單價附帶生效起迄日（`effective_from` / `effective_to`），支援長上下文階梯價與 Prompt Caching 折扣。

#### 3. 地端自建 GPU「內部轉撥定價」公式（CTO 決策利器）
讓經營層與各 BU 都能公平比較「自建地端 vs 買外部 API」：

```text
地端單月總持有成本 (Monthly_TCO)
  = 硬體折舊 (採購價 / 36~48 個月)
  + 機房電力與冷卻費 (機櫃 kW × 24 × 30 × PUE × 電價)
  + 硬體保固與人力維運分攤

地端每百萬 Token 內部參考單價 (Effective_Cost_per_1M_Tokens)
  = Monthly_TCO / (當月該資源池實際產出總 Token 數 / 1,000,000)
```
> **管理意義**：當某個 GPU 資源池利用率只有 15% 時，算出來每百萬 Token 單價會比買外部 API 還貴——這張報表會直接驅動平台團隊去推 **MIG 共享、離峰 Batch 借用與跨 BU 合池**，而不是靠口號喊優化！

#### 4. 預算治理與防爆量閉環
- **50%**：通知 Feature 負責人（Slack/Teams/Email）
- **80%**：同步通知部門主管與 AI TPM
- **100% 或短時間異常爆量（如 Agent 進入無窮迴圈）**：
  - `dev/staging` 環境 → **自動硬熔斷（HTTP 429）** 止血
  - `prod` 核心線上服務（如遊戲 NPC/客服）→ **禁止直接斷線**，改由 Gateway **自動降級路由**（例如 `corp-reasoning` → `corp-general` → `corp-fast`）並觸發 P1 告警。

---

## 5. 組織權責矩陣（RACI）— 解決跨部門卡點

依據這批 JD 盤點出的所有角色，建議建立以下清楚邊界，避免 AI TPM 職缺提到的「跨線相依與權責模糊」：

| 關鍵事項 | CTO (你) | AI 專案鐵三角 (PM/TPM/Infra) | 技術發展部 & 平台/SRE | 7×24 NOC | 資安處 (新任資安主管) | 遊戲/WEB BU 與 BI |
|---|:---:|:---:|:---:|:---:|:---:|:---:|
| 3–5 年技術藍圖與跨 BU 優先序 | **A / R** | C | C | I | C | C |
| AI 算力硬體選型與 CapEx 拍板 | **A** | **R** (驗收/設計) | C | C (機房配合) | I | I |
| 資料分級規則 (L1/L2/L3) 與授權 | **A** | C | I | I | **A / R** | C |
| AI Gateway / vLLM / FinOps 建置 | **A** | **R** | C (IDP 整合) | I | C (安全審查) | I |
| 正式上線後第一線監控與故障止血 | I | C (L3 支援) | **A / R** (L2 SRE) | **R** (L1 7×24) | C (資安事件) | I |
| 部門 AI 導入與業務 ROI 驗收 | **A** | C (TPM 追蹤) | C (工具賦能) | I | I | **R** (產品與 BI 成效) |
| 日韓 / 東南亞出海雲端架構標準 | **A** | I | **R** (Terraform/K8s) | C | C (當地合規) | **R** (業務上線) |

> *R = 執行負責、A = 最終拍板、C = 諮詢協作、I = 同步知會*

---

## 6. 分階段落地路線圖（30-60-90 天 & 中長期演進）

```mermaid
flowchart LR
    M1["Day 1–30<br/>止血・定規矩・拿數據<br/>• 簽署 L1/L2/L3 資料分級<br/>• 上線 AI Gateway + Showback MVP<br/>• 收攏外部 API 禁止直連<br/>• 完成 GPU 採購規格定案"]
    M2["Day 31–60<br/>建底座・上地端・接 IDP<br/>• 硬體燒機驗收 & AI K8s 上線<br/>• 部署 vLLM 首批模型與壓測<br/>• 接通企業 OIDC + IDP 自助發 Key<br/>• 2 個標竿 BU 場景上線驗證"]
    M3["Day 61–90<br/>規模化・交維運・出海對齊<br/>• Kueue 配額與 MIG 分池落地<br/>• 預算自動降級 + 月底對帳<br/>• 演練並正式交接 SRE + 7×24 NOC<br/>• 定稿日韓/東南亞雲端合規藍圖"]
    M4["Q2–Year 3<br/>全集團複利期<br/>• 500 人研發 AI 工作流普及<br/>• 遊戲智慧 NPC 生產規模化<br/>• 跨 BU Chargeback 成熟化<br/>• 地端+多雲一體化治理"]

    M1 --> M2 --> M3 --> M4
```

### Day 1–30：先控流量、定合規、拿真實數據
1. **與新任資安主管對齊紅線**：聯手發布集團《AI 資料分級與使用規範（L1/L2/L3）》，解開 AI TPM 卡關的跨部門資料授權問題。
2. **快速上線 AI Gateway + Token Showback MVP**：先不等待機房新 GPU，直接在既有環境部署 LiteLLM HA + Redis + Postgres，納管全集團所有外部商業 API Key，開始產出第一份「按 BU / Team / Feature 拆分」的成本週報。
3. **定案 GPU 算力中心採購規格與架構**：根據前 30 天 Gateway 收到的真實流量畫像 + 4 條 AI 專案線需求，在硬體下單/到位前鎖定卡型比例、機櫃電力網路與 K8s 拓樸。

### Day 31–60：地端算力上線與 500 人研發賦能
1. **機房硬體驗收與 AI K8s 建置**：完成 Burn-in 壓測、RKE2/kubeadm + NVIDIA GPU Operator + DCGM + MinIO/NVMe 模型快取部署。
2. **首批地端 vLLM 模型上線**：推出 `corp-fast`、`corp-general/coding`、`corp-embed`，通過 Eval 品質門檻與壓測 SLO，並將 L3 機密流量全面切往地端。
3. **打通 IDP 自助入口 + 標竿場景落地**：挑 2 個「高頻且低風險、見效快」的標竿落地：
   - **內部研發賦能**：500 位 C#/Unity/WEB 工程師與企劃的受控 AI Coding / 企劃規格輔助（直接體現「不靠加班拉產能」）。
   - **企業 RAG / 客服輔助**：結合知識庫與數據，建立可量化的客服/營運提效指標。

### Day 61–90：精細調度、預算閉環與正式交接維運
1. **GPU 資源池精細化**：啟用 **Kueue** 跨團隊配額與離峰借用、套用硬體 MIG / 共享池切分，將整體 GPU 平均利用率從初期的 20% 推向 55%–70%。
2. **FinOps 預算閉環與對帳**：啟用 50%/80%/100% 告警與生產環境自動降級機制，並產出第一份「地端折算成本 vs 外部 API」TCO 比較報表給經營層。
3. **故障演練與維運交接**：執行 GPU 掉卡、vLLM OOM、外部 API 中斷三項 Chaos 演練，確認 Prometheus/Grafana 告警與 Runbook 完整移交 **SRE + 7×24 NOC**。
4. **海外擴張技術藍圖對齊**：制定「台灣 IDC 負責核心研發與機密算力，日韓/東南亞出海服務採 AWS/GCP 多區 K8s + Terraform + CDN 落地」的雙軌標準，確保兩邊沿用同一套 CI/CD 與 DevSecOps 規範。

---

## 7. 經營層 KPI 與驗收指標（Executive Scorecard）

| 構面 | 核心指標（KPI） | 90 天目標基線 | 對應商業價值 |
|---|---|---|---|
| **治理與資安** | 集團 AI 流量經由 Gateway 納管率 | **100%**（防火牆封鎖繞道） | 杜絕金流/個資/原始碼外洩，對齊 ISO 27001 |
| **治理與資安** | L3 機密資料外流至外部 API 事件數 | **0 件** | 滿足集團資安紅線與法遵稽核 |
| **算力效率** | 地端 GPU 資源池平均有效利用率 | **≥ 55%**（含離峰 Batch 借用） | 避免昂貴 GPU 淪為孤島閒置資產 |
| **推論體驗** | 互動型服務 TTFT / 系統可用性 | TTFT **< 1.5s**、可用性 **≥ 99.9%** | 支撐遊戲智慧 NPC 與線上服務體驗 |
| **成本透明** | AI 費用可追溯至 `BU / Team / Feature` 比例 | **≥ 98%**（對帳誤差 < 1%） | 讓 CFO 與各 BU 主管看清每筆 AI ROI |
| **研發效能** | 500 人研發團隊 AI 平台月活躍滲透率 | **≥ 70%**（透過 IDP 開箱即用） | 在不靠加班文化下實質放大研發產能 |
| **可維運性** | 單節點故障/上游 API 中斷自動切換時間 | **< 30 秒**（Failover）；NOC 依 Runbook MTTR **< 15 分鐘** | 確保系統真正交接給既有 SRE / 7×24 維運 |

---

## 8. 對應子專案執行入口

本藍圖的五大工程模組已拆分為獨立子專案，各自維護完整 GSD 規格與進度：
- [01-ai-infrastructure](./01-ai-infrastructure/README.md) — AI 基礎建設（K8s / GPU Operator / 儲存 / 監控 / 交接）
- [02-llm-planning](./02-llm-planning/README.md) — LLM 規劃與建立（模型分級 / vLLM 調優 / 評測）
- [03-gpu-replanning](./03-gpu-replanning/README.md) — GPU 重新規劃（硬體驗收 / MIG 切分 / Kueue 排程 / TCO）
- [04-ai-gateway](./04-ai-gateway/README.md) — AI Gateway 建置（統一入口 / L1-L3 資料遮罩 / 路由與容錯）
- [05-token-accounting](./05-token-accounting/README.md) — Token 計算與計費（精準計量 / 地端折算 / 預算熔斷）
