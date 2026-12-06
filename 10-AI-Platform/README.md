# 10-AI-Platform — AI 平台與基礎建設專案群

> 建立日期：2026-12-03
> 管理框架：GSD（Get Shit Done）規格驅動開發（5 個子專案各自維護獨立 `.planning/`）
> 總體架構與落地藍圖：[CTO-AI-Platform-Master-Blueprint.md](./CTO-AI-Platform-Master-Blueprint.md)（含 6 層企業架構圖、端到端請求流程、五大模組具體做法、RACI 權責矩陣、30-60-90 天路線圖與經營層 KPI）

## 專案群定位

本目錄統整企業級 AI 平台從底層算力、模型服務、統一閘道到成本治理的五大核心工程方向。五個子專案彼此有清楚的上下游介面，同時保有獨立的 `.planning/`（`CONTEXT.md`、`ROADMAP.md`、`STATE.md`），可分開推進或平行開發。

## 整體架構關聯圖

```mermaid
flowchart TB
    subgraph Users["呼叫端 / 應用層"]
        APP["內部應用 / Agent / IDE / RAG 服務"]
    end

    subgraph ControlPlane["控制面與治理層"]
        GW["04-ai-gateway<br/>AI Gateway 建置<br/>(統一 API / 路由 / 限流 / Guardrails / Audit)"]
        TOK["05-token-accounting<br/>Token 計算與計費專案<br/>(精準計量 / 費率卡 / 分帳 / 預算告警)"]
    end

    subgraph ModelPlane["模型與推論服務層"]
        LLM["02-llm-planning<br/>LLM 規劃與建立<br/>(模型分級 / 推論引擎 / 量化 / 評測 / SLO)"]
        EXT["外部商業 LLM API<br/>(OpenAI / Anthropic / Gemini / Bedrock)"]
    end

    subgraph ComputePlane["算力與基礎設施層"]
        GPU["03-gpu-replanning<br/>GPU 重新規劃<br/>(現況盤點 / MIG 切分 / 排程 / 利用率優化)"]
        INFRA["01-ai-infrastructure<br/>AI 基礎建設<br/>(K8s / 網路 / 儲存 / GPU Operator / 可觀測性 / 安全)"]
    end

    APP --> GW
    GW -->|"推論請求 (內部模型)"| LLM
    GW -->|"推論請求 (外部/備援)"| EXT
    GW -->|"Usage Event / Token Log"| TOK
    TOK -.->|"配額 / 預算超限策略"| GW
    LLM --> GPU
    GPU --> INFRA
```

## 五大子專案索引

| # | 子專案目錄 | 核心定位 | 上下游依賴 | 獨立 Planning |
|---|-----------|---------|-----------|--------------|
| 01 | [01-ai-infrastructure](./01-ai-infrastructure/README.md) | **AI 基礎建設**：運算平台、網路、模型儲存、GPU Operator、可觀測性與資安基線 | 為 02 / 03 / 04 / 05 提供底座 | `01-ai-infrastructure/.planning/` |
| 02 | [02-llm-planning](./02-llm-planning/README.md) | **LLM 規劃與建立**：模型選型分級、推論引擎部署、量化與快取策略、評測與生命週期 | 依賴 01 與 03；供 04 路由調用 | `02-llm-planning/.planning/` |
| 03 | [03-gpu-replanning](./03-gpu-replanning/README.md) | **GPU 重新規劃**：現有 GPU 資產與利用率盤點、MIG/Time-Slicing/MPS 切分、排程器與 TCO 重規劃 | 建構於 01；直接決定 02 承載能力 | `03-gpu-replanning/.planning/` |
| 04 | [04-ai-gateway](./04-ai-gateway/README.md) | **AI Gateway 建置**：統一 OpenAI 相容入口、多模型路由與容錯、Virtual Key / RBAC / 限流 / Guardrails | 對接 02 與外部 API；輸出 Usage 事件給 05 | `04-ai-gateway/.planning/` |
| 05 | [05-token-accounting](./05-token-accounting/README.md) | **Token 計算與計費專案**：精準 Token 計量（含快取/推理/串流）、費率版本管理、租戶分帳（Showback/Chargeback）與異常告警 | 消費 04 的計量日誌；回饋配額/預算狀態給 04 | `05-token-accounting/.planning/` |

## 建議推進順序

```mermaid
flowchart LR
    P1["Wave 1: 盤點與底座<br/>03-gpu-replanning (盤點)<br/>01-ai-infrastructure (底座)"]
    P2["Wave 2: 統一入口與計量<br/>04-ai-gateway (MVP)<br/>05-token-accounting (MVP)"]
    P3["Wave 3: 自建模型上線<br/>02-llm-planning (推論集群)<br/>03-gpu-replanning (切分與排程落地)"]
    P4["Wave 4: 閉環治理<br/>預算熔斷 / 自動擴縮容 / TCO 優化"]

    P1 --> P2 --> P3 --> P4
```

> **實務建議**：若企業內部已經開始使用外部商業 API 或零散 GPU，可優先在 Wave 1 做 **GPU 現況盤點**與**基礎設施定調**，並盡快上線 **AI Gateway + Token Accounting MVP**（先收攏流量、看清成本與用量），再逐步導入自建 LLM 與 GPU 精細排程。

## GSD 恢復指令（按子專案貼入）

```text
# 01 AI 基礎建設
Read 10-AI-Platform/01-ai-infrastructure/.planning/STATE.md and ROADMAP.md, then tell me current progress.

# 02 LLM 規劃與建立
Read 10-AI-Platform/02-llm-planning/.planning/STATE.md and ROADMAP.md, then tell me current progress.

# 03 GPU 重新規劃
Read 10-AI-Platform/03-gpu-replanning/.planning/STATE.md and ROADMAP.md, then tell me current progress.

# 04 AI Gateway 建置
Read 10-AI-Platform/04-ai-gateway/.planning/STATE.md and ROADMAP.md, then tell me current progress.

# 05 Token 計算與計費專案
Read 10-AI-Platform/05-token-accounting/.planning/STATE.md and ROADMAP.md, then tell me current progress.
```
