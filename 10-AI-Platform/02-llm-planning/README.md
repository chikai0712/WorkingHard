# 02 — LLM 規劃與建立（LLM Planning & Deployment）初始規格與設計草案

> 狀態：Phase 0 — 需求與模型選型定調（Draft v0.1）
> Planning 目錄：[CONTEXT.md](./.planning/CONTEXT.md) ｜ [ROADMAP.md](./.planning/ROADMAP.md) ｜ [STATE.md](./.planning/STATE.md)

---

## 1. 架構定位

本專案負責規劃、建置與營運企業內部的**大型語言模型（LLM）推論服務層（Model & Inference Serving Layer）**。目標是建立分級明確的模型目錄（Model Catalog），選擇合適的推論引擎與量化/快取策略，定義 TTFT / TPOT 等效能 SLO，並提供標準 OpenAI 相容端點給 `04-ai-gateway` 統一納管。

### 涵蓋範圍

1. **模型分級與選型（Model Tiering & Catalog）**：
   - **Fast / Small Tier**（7B–14B）：分類、摘要、結構化擷取、低延遲自動化
   - **General / Coding Tier**（32B–72B / MoE）：內部知識問答、程式碼輔助、Agent 工具呼叫
   - **Reasoning / Flagship Tier**（自建大參數或外部商業 API）：複雜架構分析、長上下文深度推理
   - **Embedding & Reranker Tier**：RAG 檢索向量化與重排序模型
2. **推論引擎與部署架構（Inference Serving）**：vLLM / SGLang / TensorRT-LLM 部署、Prefix Caching、Continuous Batching、Tensor Parallelism（TP）與 Pipeline Parallelism（PP）、多副本負載平衡（KV-Cache-Aware Routing）。
3. **效能、量化與容量建模（Performance & Quantization）**：BF16 / FP8 / AWQ / GPTQ 精度與速度權衡、Max Context Length 與 KV Cache VRAM 估算、壓力測試（TTFT、TPOT、Throughput tokens/s）。
4. **模型評測與生命週期（Evaluation & Lifecycle）**：內部 Benchmark 測試集、版控與金絲雀切換（Canary Rollout）、安全對齊與回滾機制。

---

## 2. 參考架構圖

```mermaid
flowchart LR
    GW["04-ai-gateway<br/>(統一 API 入口)"]

    subgraph Serving["LLM Serving Plane (Namespace: llm-serving)"]
        ROUTER["KV-Cache-Aware Router<br/>(llm-d / vLLM Router / Envoy)"]

        subgraph TierS["Small / Fast Pool"]
            VLLM_S["vLLM / SGLang<br/>7B~14B (FP8/AWQ)"]
        end

        subgraph TierM["General / Coding Pool"]
            VLLM_M["vLLM / SGLang<br/>32B~72B / MoE (TP=2/4)"]
        end

        subgraph TierE["Embedding & Reranker"]
            EMB["TEI / vLLM Embedding"]
        end
    end

    subgraph Lifecycle["模型資產與評測"]
        REG["Model Registry<br/>(版本 / 授權 / 核准清單)"]
        EVAL["Eval & Benchmark Suite<br/>(品質 / TTFT / TPOT / 壓力測試)"]
    end

    GW --> ROUTER
    ROUTER --> TierS
    ROUTER --> TierM
    ROUTER --> TierE
    REG --> Serving
    EVAL -.->|"上線前驗證"| Serving
```

---

## 3. 技術選型清單（候選比較）

| 領域 | 候選方案 | 優勢 | 適用場景 / 備註 |
|------|---------|------|----------------|
| **推論引擎（主力）** | **vLLM**（推薦首選）vs **SGLang** vs **TensorRT-LLM** | vLLM 生態最廣、支援模型最快；SGLang 在 Prefix Caching / 結構化輸出與 MoE 效能極佳；TRT-LLM 在 NVIDIA 硬體極致吞吐最強但建置門檻高 | 建議以 vLLM 或 SGLang 作為主推論引擎 |
| **開發/單機輕量** | Ollama / llama.cpp | 上手快、適合個人開發或邊緣端 | 不建議作為高併發生產多租戶主力 |
| **Embedding / Reranker** | Text Embeddings Inference (TEI) / vLLM / Infinity | 延遲低、資源佔用少、可與 LLM 分池部署 | 建議與生成模型分離，避免搶佔顯存 |
| **量化策略** | FP8（H100/H200/L40S 優先）vs AWQ/GPTQ INT4（A100/L40/舊卡）vs BF16 | FP8 幾乎無損且吞吐提升顯著；INT4 可大幅節省 VRAM | 需依實際 GPU 架構（Ampere / Ada / Hopper / Blackwell）決定 |
| **壓測與評測工具** | GuideLLM / vLLM benchmark / EvalScope / lm-eval-harness | 可量化比較 TTFT、TPOT、QPS 與模型回答品質 | 模型升級或量化前後必跑回歸測試 |

---

## 4. 待決策項目（Open Decisions）

- [ ] **D1 — 業務場景與工作負載畫像**：主要服務哪些情境（內部 Chat / RAG / Coding Assistant / Agent 自動化 / 批次資料處理）？平均輸入/輸出 Token 長度與尖峰併發數（Concurrency）為何？
- [ ] **D2 — 自建與外部 API 邊界**：哪些資料必須留在自建模型（機密程式碼、客戶資料、內網維運日誌），哪些可走外部商業 API（OpenAI / Claude / Gemini）？
- [ ] **D3 — 授權與合規清單**：開源模型是否限定 Apache 2.0 / MIT 商業友善授權（如 Qwen / DeepSeek / Mistral / Llama 授權條款審核）？
- [ ] **D4 — 效能 SLO 目標**：互動式對話的 TTFT（例如 `< 1.5s`）、輸出速度 TPOT（例如 `> 30 tok/s`）與系統可用性目標為何？
- [ ] **D5 — 微調（Fine-tuning）需求**：第一階段是否僅做 Prompt + RAG + 推論部署，還是需要規劃 LoRA / SFT 訓練流程？

---

## 5. 跨專案介面定義

| 對接子專案 | 本專案提供什麼 | 需要對方提供什麼 |
|-----------|--------------|----------------|
| `01-ai-infrastructure` | 模型儲存容量需求、容器映像與健康檢查規格 | K8s GPU 節點、模型高速快取儲存、Prometheus 抓取 |
| `03-gpu-replanning` | 各 Tier 模型的 VRAM / TP / 副本數 / 併發算力需求 | 可用 GPU 型號、切分規格（MIG / 整卡）與排程配額 |
| `04-ai-gateway` | 標準 OpenAI 相容端點（`/v1/chat/completions`, `/v1/embeddings`）與模型別名 | 統一認證、限流、錯誤重試與 Fallback 策略 |
| `05-token-accounting` | 準確的 `usage`（prompt / completion / cached / reasoning tokens）與推論成本基線 | 成本分攤模型（自建 GPU 折舊/電費換算每百萬 Token 參考價） |
