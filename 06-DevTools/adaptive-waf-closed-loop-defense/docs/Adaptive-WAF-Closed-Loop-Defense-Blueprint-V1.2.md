# Adaptive WAF Closed-Loop Defense Blueprint

| 欄位 | 內容 |
|------|------|
| **Document Type** | Architecture Blueprint |
| **Project Name** | Adaptive WAF Closed-Loop Defense Blueprint |
| **Version** | V1.2.1 |
| **Status** | Technical Issues Fixed（Critical Issues Resolved） |
| **Audience** | Architecture Review / Security Architecture / Platform Engineering |
| **Language** | Traditional Chinese |

---

## Document Control

| Version | Date | Summary |
|---------|------|---------|
| V1.2 Draft 1 | 2026-08-01 | Milestone 1～4：完成完整 Architecture Blueprint（Chapter 1～12 + Appendix） |
| V1.2.1 | 2026-08-01 | Technical Review：修正 Critical Issues（API Rate Limit Handling / Blocked Traffic Feedback） |

### Revision Scope for V1.2 Draft 1

本版已完成完整 Architecture Blueprint：

- ✅ 文件資訊與架構邊界（Chapter 1）
- ✅ 系統架構與元件職責（Chapter 2～3）
- ✅ Log 與 Event Framework（Chapter 4～5）
- ✅ Detection 與 Closed-Loop（Chapter 6～7）
- ✅ Log Processing（Chapter 8）
- ✅ Adaptive Defense Decision Framework（Chapter 9）
- ✅ Progressive Enforcement Lifecycle（Chapter 10）
- ✅ Safety Guard & Governance（Chapter 11）
- ✅ Operational Flow（Chapter 12）
- ✅ Appendix（Log Mapping / Policy Mapping / Progressive TTL Flow / Glossary）

本版本可作為 Architecture Review 與後續 Detailed Design 的基礎文件。

---

## Table of Contents

| Chapter | Title | Status |
|---------|-------|--------|
| 1 | 文件資訊 | ✅ V1.2 |
| 2 | System Architecture | ✅ V1.2 |
| 3 | Component Overview | ✅ V1.2 |
| 4 | Log Source Framework | ✅ V1.2 |
| 5 | Event Flow Framework | ✅ V1.2 |
| 6 | Detection Flow | ✅ V1.2 |
| 7 | Closed-Loop Defense | ✅ V1.2 |
| 8 | Log Processing Framework | ✅ V1.2 |
| 9 | Adaptive Defense Decision Framework | ✅ V1.2 |
| 10 | Progressive Enforcement Lifecycle | ✅ V1.2 |
| 11 | Safety Guard & Governance | ✅ V1.2 |
| 12 | Operational Flow | ✅ V1.2 |
| A | Appendix — Log Mapping / Policy Mapping / Progressive TTL Flow / Glossary | ✅ V1.2 |

---

## Architecture Boundary

本文件**只討論**：

- 架構
- 流程
- Log 流向
- Policy 流向
- Closed Loop
- 元件責任

本文件**不討論**：

- Kafka Topic Schema
- Flink SQL
- API Payload
- CDN Vendor API
- 程式碼
- Kubernetes YAML
- Database Schema

---

# 整體架構總覽圖

本圖展示 Adaptive WAF Closed-Loop Defense 的完整架構與資料流向。

```text
                    Internet
                        │
                        ▼
                 ┌──────────────┐
                 │  CDN / Edge  │
                 │     WAF      │
                 └──────────────┘
        (第一層：既有規則即時防禦)
                        │
        ┌───────────────┴───────────────┐
        │                               │
   已命中規則                       未命中規則
        │                               │
        ▼                               ▼
   Edge Block              Load Balancer / API Gateway
                                        │
                                        ▼
                                Application Services
                                        │
                        ┌───────────────┼───────────────┐
                        │               │               │
                        ▼               ▼               ▼
                  Authentication   Business Logic   Infrastructure
                                        │
                        ┌───────────────┴───────────────┐
                        │                               │
                        ▼                               ▼
                  Log Collector ◄──────────────── Metrics Collector
                        │
                        └───────────────┬───────────────┘
                                        ▼
                            ┌───────────────────────┐
                            │  Kafka Event Platform │
                            │   (事件匯流排)         │
                            └───────────────────────┘
                                        │
                        ┌───────────────┴───────────────┐
                        │                               │
                        ▼                               ▼
            Flink / CEP / Risk Engine          Feedback Analysis
                (即時行為分析與風險評估)              (回饋驗證)
                        │                               │
                        └───────────────┬───────────────┘
                                        ▼
                            ┌───────────────────────┐
                            │  Policy Generator     │
                            │  (產生防禦策略意圖)     │
                            └───────────────────────┘
                                        │
                                        ▼
                            ┌───────────────────────┐
                            │  Policy Validator     │
                            │  (驗證合法性與衝突)     │
                            └───────────────────────┘
                                        │
                                        ▼
                            ┌───────────────────────┐
                            │    Safety Guard       │
                            │ (影響範圍與配額檢查)    │
                            └───────────────────────┘
                                        │
                                        ▼
                            ┌───────────────────────┐
                            │   Policy Database     │
                            │  (狀態與生命週期管理)   │
                            └───────────────────────┘
                                        │
                                        ▼
                            ┌───────────────────────┐
                            │  Policy Orchestrator  │
                            │ (CDN/WAF 回寫與同步)  │
                            └───────────────────────┘
                                        │
                                        ▼
                            ┌───────────────────────┐
                            │   CDN / WAF API       │
                            └───────────────────────┘
                                        │
                                        ▼
                            ┌───────────────────────┐
                            │  Edge Policy Sync     │
                            │   (新規則生效)         │
                            └───────────────────────┘
                                        │
                                        ▼
                            ┌───────────────────────┐
                            │   Rule Hit Event      │
                            │   (命中回饋)           │
                            └───────────────────────┘
                                        │
                                        └──────────► 回到 Kafka Event Platform
                                                      (形成 Closed Loop)
```

---

## 架構解讀

| 區段 | 說明 |
|------|------|
| **Edge Layer** | CDN / WAF 執行第一層即時防禦，已知攻擊直接阻擋 |
| **Application Layer** | 未命中規則的流量進入後端服務 |
| **Observability Layer** | Log Collector 統一收集多來源事件 |
| **Event Bus** | Kafka 作為安全事件匯流排 |
| **Analysis Layer** | Flink / CEP / Risk Engine 進行行為與風險分析 |
| **Decision Layer** | Generator → Validator → Safety Guard → Policy DB |
| **Enforcement Layer** | Orchestrator 透過 CDN API 回寫 Edge |
| **Feedback Loop** | Rule Hit 回流 Kafka，形成閉環 |

---

## 關鍵設計原則

1. **雙階段防禦**：Edge 即時防禦 + 後端持續學習
2. **決策與執行分離**：Analysis 產生意圖，Orchestrator 執行同步
3. **多層閘門**：Validator → Safety Guard → Policy DB → Orchestrator
4. **Feedback 必須回流**：Rule Hit 回到 Event Platform 才算閉環
5. **Progressive Enforcement**：依 Offense Count 漸進延長 TTL

---

# Chapter 1 文件資訊

## 1.1 文件目的

本文件說明 Adaptive WAF Closed-Loop Defense Architecture Blueprint，定義整體防禦架構、元件職責、資料流向、Log 蒐集方式、事件分析流程及 Policy 閉環機制，作為後續詳細設計與系統實作的依據。

本 Blueprint 的定位如下：

| 定位 | 說明 |
|------|------|
| 是什麼 | 架構藍圖（Architecture Blueprint） |
| 不是什麼 | 詳細設計規格書（Detailed Design Spec） |
| 主要用途 | 架構審查、範圍對齊、元件責任釐清、閉環流程共識 |
| 後續產出 | 可依本文件延伸 Detailed Design、Implementation Plan、Vendor Integration Spec |

---

## 1.2 適用範圍

本架構適用於下列環境與部署型態：

- CDN / WAF
- API Gateway
- Web Application
- Kubernetes
- Hybrid Cloud
- Public Cloud
- Data Center

主要保護對象包括：

- Web Application
- API Service
- Authentication Service
- Payment Service
- Gaming Platform
- Member Center

適用原則：

1. 流量可經由 CDN / Edge WAF 進入
2. 系統可產生可關聯的多來源 Log
3. 防禦策略可回寫至 Edge 執行點
4. 具備事件匯流排與即時分析能力（概念層，不綁定特定實作）

---

## 1.3 文件範圍

### 1.3.1 本文件涵蓋

- 整體架構
- 元件職責
- Log Framework
- Event Flow
- Detection Flow
- Policy Framework
- Policy Lifecycle
- Safety Guard
- Progressive TTL

> 註：V1.2 已完成 Chapter 1～8；Policy Framework 以降章節將於 Milestone 3～4 補齊，但已列入本文件正式目錄。

### 1.3.2 本文件不涵蓋

- Vendor API
- Kafka Implementation
- Flink Implementation
- Database Design
- Deployment Guide

### 1.3.3 閱讀指引

| 讀者角色 | 建議閱讀重點 |
|----------|--------------|
| Architecture Reviewer | Chapter 2、3、後續 Closed-Loop / Policy 章節 |
| Security Architect | Chapter 3、4、後續 Detection / Safety Guard |
| Platform / SRE | Chapter 2、4、後續 Event Flow / Feedback |
| Engineering Lead | Chapter 1.3、3（責任邊界）後再進入 Detailed Design |

---

# Chapter 2 System Architecture

## 2.1 Architecture Overview

本架構採用**雙階段防禦模式（Two-Stage Defense）**。

### 第一階段 — Edge Immediate Defense

CDN / WAF 負責第一層即時防禦，利用既有 WAF Policy、Bot Protection、Rate Limiting 等能力，快速阻擋已知攻擊。

未命中既有規則的流量則繼續進入後端系統。

第一階段的設計目標：

- 低延遲阻擋已知攻擊
- 在 Edge 消化可立即判定的威脅
- 減少後端與分析平面的無效負載

### 第二階段 — Adaptive Closed-Loop Defense

所有通過 CDN 的流量事件將持續送入 Kafka Event Platform。

Flink、CEP 與 Risk Engine 針對通過流量進行行為分析，判斷是否存在異常模式。

若確認為異常事件，則產生新的 Policy，透過 Policy Orchestrator 回寫 CDN / WAF。

後續相同攻擊於 CDN Edge 即可直接阻擋。

第二階段的設計目標：

- 從「通過流量」中學習未知或變體攻擊
- 將分析結果轉為可執行 Policy
- 形成偵測 → 決策 → 回寫 → 回饋的閉環

### 雙階段關係

```text
已知攻擊  ──►  Stage 1：Edge 即時阻擋
未知 / 變體 ──► Stage 2：行為分析 → Policy 生成 → Edge 同步
同步完成後 ──► 後續同類攻擊回到 Stage 1 直接阻擋
```

關鍵原則：

1. Stage 1 優先處理已知威脅，不等待分析結果
2. Stage 2 不以取代 Stage 1 為目標，而是持續強化 Stage 1
3. Closed Loop 的終點不是告警，而是可驗證的 Edge Policy 生效與回饋

---

## 2.2 High-Level Architecture

```text
                        Internet
                            │
                            ▼
                    CDN / Edge WAF
             (第一層即時防禦與已知攻擊阻擋)
                            │
          ┌─────────────────┴─────────────────┐
          │                                   │
     已命中規則                          未命中規則
          │                                   │
          ▼                                   ▼
    Edge Block                    Load Balancer / API Gateway
                                              │
                                              ▼
                                     Application Service
                                              │
                                              ▼
                                         Log Collector
                                              │
                                              ▼
                                      Kafka Event Platform
                                              │
                                              ▼
                                   Flink / CEP / Risk Engine
                                              │
                                              ▼
                                      Policy Generator
                                              │
                                              ▼
                                      Policy Validator
                                              │
                                              ▼
                                        Safety Guard
                                              │
                                              ▼
                                           Policy DB
                                              │
                                              ▼
                                    Policy Orchestrator
                                              │
                                              ▼
                                      CDN / WAF API
                                              │
                                              ▼
                                 Edge Policy Synchronization
                                              │
                                              ▼
                                    Rule Hit Feedback Log
                                              │
                                              ▼
                                      Kafka Event Platform
```

### 2.2.1 架構解讀

| 區段 | 說明 |
|------|------|
| Ingress / Edge | CDN / Edge WAF 執行已知規則，決定 Block 或放行 |
| Application Path | 未命中規則的流量進入 LB / API Gateway / Application |
| Observability Path | 各層 Log 經 Log Collector 標準化後進入 Event Platform |
| Detection Path | Flink / CEP / Risk Engine 進行行為與風險分析 |
| Policy Path | Generator → Validator → Safety Guard → Policy DB → Orchestrator |
| Enforcement Sync | Orchestrator 透過 CDN / WAF API 完成 Edge 同步 |
| Feedback Path | Rule Hit Feedback Log 回流 Event Platform，形成閉環可觀測性 |

### 2.2.2 閉環摘要（預覽）

完整 Closed-Loop Flow 將於 Milestone 2 展開。此處先定義閉環的架構層意義：

```text
Observe → Detect → Decide → Enforce → Feedback → Observe
```

- **Observe**：多來源 Log 進入 Event Platform
- **Detect**：行為分析與風險判斷
- **Decide**：Policy 產生、驗證與安全門檻檢查
- **Enforce**：Policy Orchestrator 回寫 Edge
- **Feedback**：規則命中與效果回饋再次進入 Event Platform

---

# Chapter 3 Component Overview

本架構由九個主要元件組成。

| 元件 | 主要職責 |
|------|----------|
| CDN / WAF | 第一層即時防禦、執行最終阻擋策略 |
| Log Collector | 收集並標準化各來源 Log |
| Kafka Event Platform | 安全事件匯流排與事件分發 |
| Flink / Risk Engine | 即時行為分析與風險判斷 |
| Policy Generator | 根據分析結果產生防禦策略 |
| Policy Validator | 驗證策略合法性與影響範圍 |
| Safety Guard | 避免誤判、控制 API 與 Rule 配額 |
| Policy DB | 管理 Policy 狀態與生命週期 |
| Policy Orchestrator | 回寫 CDN / WAF 並管理策略更新 |

## 3.1 元件責任邊界

### CDN / WAF

- 執行 Edge 即時防禦
- 套用既有與動態同步的 Policy
- 產出 Access / Security / Rule Hit 相關 Log
- 作為最終 Enforcement Point

### Log Collector

- 收集 CDN、WAF、LB、Application、Authentication、Infrastructure 等來源 Log
- 進行欄位標準化與事件正規化
- 將標準化事件送入 Kafka Event Platform
- 不負責風險判斷或 Policy 決策

### Kafka Event Platform

- 作為安全事件匯流排
- 承接原始與回饋事件
- 向分析與政策相關下游分發事件
- 不內建業務防禦決策邏輯

### Flink / CEP / Risk Engine

- 對通過流量與關聯事件進行即時或近即時分析
- 識別異常行為模式與風險訊號
- 輸出可供 Policy Generator 使用的分析結論
- 不直接回寫 CDN / WAF

### Policy Generator

- 將分析結論轉換為候選防禦策略
- 定義策略意圖與建議作用範圍
- 產出待驗證的 Policy Candidate
- 不略過 Validator 與 Safety Guard

### Policy Validator

- 驗證策略合法性
- 評估影響範圍與衝突風險
- 過濾明顯不合理或越權的策略
- 不負責最終配額與安全門檻裁決

### Safety Guard

- 防止誤判造成大範圍誤擋
- 控制 API 呼叫與 Rule 數量配額
- 作為 Policy 進入生效前的安全閘門
- 不取代 Validator 的合法性檢查

### Policy DB

- 保存 Policy 狀態與生命週期資訊
- 作為策略狀態的權威來源（System of Record，概念層）
- 支援後續查詢、更新、過期與退役流程
- 不直接對 Edge 下發變更

### Policy Orchestrator

- 依已核准 Policy 執行 CDN / WAF 回寫
- 管理策略更新與同步狀態
- 確保 Enforcement 路徑可追蹤
- 不自行發明新的防禦策略

## 3.2 元件互動原則

1. **偵測與執行分離**：Risk Engine 負責判斷，Orchestrator 負責回寫
2. **決策需經閘門**：Generator 產出後必須經過 Validator 與 Safety Guard
3. **狀態集中、執行分散**：Policy 狀態由 Policy DB 管理，執行在 Edge
4. **回饋必須回流**：Rule Hit Feedback 必須回到 Event Platform，閉環才成立

---

# Chapter 4 Log Source Framework

本架構採用**多來源 Log 關聯分析**，不依賴單一資料來源。

| Log Source | 主要用途 |
|------------|----------|
| CDN Access Log | 分析流量來源與分布 |
| WAF Security Log | 確認既有規則命中情況 |
| Load Balancer Log | 分析連線與服務負載 |
| Application Log | 分析 API 與業務行為 |
| Authentication Log | 分析登入、驗證與 Session |
| Infrastructure Metrics | 驗證系統資源是否受到影響 |

所有 Log 經由 Log Collector 標準化後送入 Kafka Event Platform，作為後續分析依據。

## 4.1 設計原則

1. **多來源關聯**：單一 Log 不足以構成高信心風險判斷
2. **先標準化、後分析**：分析平面消費的是標準化事件，而非各系統原始格式
3. **通過流量同樣重要**：未被 Edge 阻擋的流量事件，是第二階段學習的核心輸入
4. **回饋 Log 同等重要**：Rule Hit Feedback 用於驗證 Policy 是否真正生效與有效

## 4.2 Log 流向（概念）

```text
CDN Access Log ────────┐
WAF Security Log ──────┤
Load Balancer Log ─────┤
Application Log ───────┼──► Log Collector ──► Kafka Event Platform
Authentication Log ────┤
Infrastructure Metrics ┘
                              │
                              ▼
                    Flink / CEP / Risk Engine
```

另有一條閉環回饋路徑：

```text
Edge Policy Enforcement
        │
        ▼
Rule Hit Feedback Log
        │
        ▼
Kafka Event Platform
```

## 4.3 各來源在閉環中的角色

| Log Source | 在 Observe 階段的角色 | 在 Feedback 階段的角色 |
|------------|----------------------|------------------------|
| CDN Access Log | 提供流量基線與來源分布 | 觀察 Policy 生效後流量變化 |
| WAF Security Log | 確認已知規則命中 | 驗證新規則是否命中預期攻擊 |
| Load Balancer Log | 觀察後端連線與異常集中度 | 輔助判斷是否仍有攻擊穿透 |
| Application Log | 關聯 API / 業務異常行為 | 驗證誤擋或漏擋對業務的影響 |
| Authentication Log | 偵測登入暴力、異常 Session | 驗證帳號相關 Policy 效果 |
| Infrastructure Metrics | 交叉驗證是否出現資源異常 | 評估防禦動作對系統穩定度影響 |

## 4.4 Chapter 4 小結

截至 Chapter 4，本 Blueprint 已確立：

1. 文件定位為 Architecture Blueprint，而非實作規格書
2. 防禦模式為 Stage 1 Edge 即時防禦 + Stage 2 Adaptive Closed-Loop
3. 九大元件的責任邊界已定義
4. 多來源 Log Framework 與標準化流向已定義
5. Closed Loop 以 Feedback 回流 Event Platform 作為必要條件

---

# Chapter 5 Event Flow Framework

## 5.1 Event Flow Overview

Adaptive WAF Closed-Loop Defense 採用 Event-Driven Architecture，所有安全事件皆以統一事件流方式進行處理。

事件來源不限於單一設備，而是整合 CDN、WAF、Load Balancer、Application、Authentication 與 Infrastructure 等多種來源，形成完整的安全事件鏈。

所有事件皆經由 Log Collector 統一收集後送入 Kafka Event Platform，提供後續分析與策略判斷。

整體流程如下：

```text
Internet
    │
    ▼
CDN / WAF
    │
    ▼
Origin Service
    │
    ▼
Log Collector
    │
    ▼
Kafka Event Platform
    │
    ▼
Risk Analysis
    │
    ▼
Policy Decision
    │
    ▼
CDN/WAF API
```

### 5.1.1 架構層解讀

| 區段 | 說明 |
|------|------|
| Edge Ingress | CDN / WAF 接收流量並執行既有 Policy |
| Origin Path | 未阻擋流量進入 Origin Service |
| Collection Path | Log Collector 統一收集多來源事件 |
| Event Bus | Kafka Event Platform 作為事件匯流排 |
| Analysis & Decision | Risk Analysis → Policy Decision |
| Enforcement | 透過 CDN / WAF API 回寫 Edge |

---

## 5.2 Event Processing Flow

事件處理流程分為六個階段。

### Phase 1：Event Collection

收集所有安全事件。

主要來源包括：

- CDN Access Log
- CDN WAF Log
- Load Balancer Log
- Application Log
- Authentication Log
- Infrastructure Metrics

此階段不進行任何判斷，僅負責完整收集事件。

### Phase 2：Event Normalization

不同設備產生的 Log 格式不同，因此需要進行標準化。

主要目的：

- 統一時間格式
- 統一來源資訊
- 建立事件關聯
- 保留原始資料

經標準化後即可供所有分析模組使用。

> Blueprint 層原則：標準化定義「統一欄位與關聯能力」，不定義具體 Schema 或序列化格式。

### Phase 3：Behavior Analysis

分析事件是否存在異常行為。

分析方向包括：

- Request Frequency
- API Usage Pattern
- Login Behavior
- Session Behavior
- Device Behavior
- ASN Distribution
- Geographic Distribution

此階段主要建立行為模型，不直接產生阻擋策略。

### Phase 4：Risk Evaluation

將多個事件綜合評估。

判斷內容包括：

- 是否持續異常
- 是否影響系統
- 是否符合攻擊特徵
- 是否需要採取防禦措施

完成後產生 Risk Event。

### Phase 5：Policy Decision

Risk Event 經 Policy Framework 評估後，決定：

- 是否建立新 Policy
- 採用何種防禦方式
- 是否更新既有 Policy
- 是否需要人工確認

> Policy Framework 細節見 Milestone 3（Chapter 9 起）。

### Phase 6：Closed-Loop Feedback

所有已下發至 CDN / WAF 的 Policy，仍持續收集 Rule Hit Log。

Rule Hit Log 將再次送回 Kafka，形成完整 Closed Loop。

### 5.2.1 六階段責任對照

| Phase | 主要產出 | 不做什麼 |
|-------|----------|----------|
| Event Collection | 原始事件匯入 | 不做風險判斷 |
| Event Normalization | 標準化事件 | 不產生 Policy |
| Behavior Analysis | 行為訊號 / 模型觀察 | 不直接下發阻擋 |
| Risk Evaluation | Risk Event | 不直接呼叫 CDN API |
| Policy Decision | Policy 決策意圖 | 不略過 Safety Guard |
| Closed-Loop Feedback | Rule Hit / 效果回饋 | 不以單次命中結束閉環 |

---

# Chapter 6 Detection Flow

## 6.1 Detection Principle

本架構採用兩階段偵測模式。

第一階段由 CDN / WAF 依據既有規則阻擋已知攻擊。

第二階段則針對 CDN 已放行的流量，進行行為分析。

此方式可避免僅依賴 Signature 或固定 Rule，而能持續發現未知攻擊模式。

| 階段 | 偵測對象 | 決策依據 | 結果 |
|------|----------|----------|------|
| Stage 1 | 進入 Edge 的即時流量 | 既有 Policy / Signature / Rate Limit | Block 或 Allow |
| Stage 2 | 已放行流量事件 | 行為模式與風險評估 | Policy Recommendation |

---

## 6.2 Detection Workflow

```text
Attack Traffic
        │
        ▼
CDN/WAF Existing Policy
        │
 ┌──────┴──────┐
 │             │
 ▼             ▼
Blocked     Allowed
                │
                ▼
         Event Collection
                │
                ▼
        Behavior Analysis
                │
                ▼
         Risk Evaluation
                │
                ▼
       Policy Recommendation
```

### 6.2.1 流程重點

1. **Blocked 路徑**：已知攻擊在 Edge 結束，仍可產生 Security Event 供後續統計與回饋
2. **Allowed 路徑**：才是第二階段偵測的核心輸入
3. **Policy Recommendation**：是 Detection 的輸出，不是最終 Enforcement
4. **Enforcement**：必須進入 Policy Framework 與 Closed-Loop 路徑後才生效

---

## 6.3 Detection Scope

第二階段分析主要針對：

- Layer 7 DDoS
- API Abuse
- Credential Stuffing
- Bot Traffic
- Session Abuse
- Cache Bypass
- Application Layer Attack

未來可擴充：

- DNS Abuse
- Business Logic Abuse
- UEBA
- Threat Intelligence

### 6.3.1 Scope 邊界

| 屬於本 Blueprint 偵測範圍 | 不在本階段展開 |
|---------------------------|----------------|
| 行為異常與風險模式識別 | 具體演算法參數 |
| 多來源事件關聯後的偵測結論 | Vendor 專屬偵測規則語法 |
| Policy Recommendation 產生條件（概念） | 模型訓練資料集與特徵工程細節 |

---

# Chapter 7 Closed-Loop Defense

## 7.1 Closed-Loop Overview

本架構最大的特色為：

**已放行流量仍持續接受分析。**

傳統 WAF 僅能依據當下 Rule 判斷。

Adaptive WAF 則持續分析已通過 CDN 的流量。

若發現異常，可立即建立新的 Policy，重新回寫至 CDN / WAF，形成真正的 Closed Loop。

| 傳統 WAF | Adaptive Closed-Loop |
|----------|----------------------|
| 以當下既有 Rule 即時判斷為主 | 既有 Rule + 持續分析已放行流量 |
| 未命中即放行，通常結束 | 放行後仍進入事件分析 |
| 新規則多依賴人工更新 | 可由 Risk → Policy → Edge 形成閉環 |
| 回饋常止於告警 | 回饋必須回到 Event Platform |

---

## 7.2 Closed-Loop Flow

```text
Internet
        │
        ▼
CDN Existing Policy
        │
        ▼
Allowed Traffic
        │
        ▼
Kafka Event Platform
        │
        ▼
Behavior Analysis
        │
        ▼
Risk Decision
        │
        ▼
Policy Framework
        │
        ▼
CDN/WAF API
        │
        ▼
New Edge Policy
        │
        ▼
Future Requests Blocked
```

### 7.2.1 閉環成立條件

Closed Loop 只有在以下條件同時成立時才算完整：

1. 已放行流量可持續被觀察
2. 分析結果可轉成 Policy 決策
3. Policy 可回寫至 Edge Enforcement Point
4. Enforcement 結果可透過 Feedback 回流 Event Platform
5. 後續同類請求可在 Edge 被直接處理

---

## 7.3 Feedback Mechanism

所有已生效 Policy，皆持續收集：

- Rule Hit
- Challenge Result
- Enforcement Result
- Traffic Trend

Feedback Event 將再次回到 Kafka，形成持續學習與優化的防禦循環。

```text
New Edge Policy
      │
      ▼
Enforcement at CDN / WAF
      │
      ├─ Rule Hit
      ├─ Challenge Result
      ├─ Enforcement Result
      └─ Traffic Trend
              │
              ▼
      Feedback Event
              │
              ▼
      Kafka Event Platform
              │
              ▼
      Behavior / Risk Re-evaluation
```

### 7.3.1 Feedback 的架構用途

| Feedback 類型 | 用途 |
|---------------|------|
| Rule Hit | 驗證新 Policy 是否命中預期攻擊 |
| Challenge Result | 評估 Challenge 類策略的有效性與誤傷風險 |
| Enforcement Result | 確認策略是否成功下發並生效 |
| Traffic Trend | 觀察封鎖後流量變化，支援 TTL 與策略調整 |

### 7.3.2 Blocked Traffic Feedback

已阻擋流量同樣需要進入 Feedback Loop。

許多架構在 Edge Block 後即結束流程，但實際上已阻擋流量也應該被持續分析：

| 分析目的 | 說明 |
|----------|------|
| False Positive 偵測 | 若正常使用者回報無法存取，需檢查是否誤判 |
| 攻擊持續性評估 | 觀察 Block Count 是否持續增加，判斷攻擊是否仍在進行 |
| 防禦等級調整 | 若 Challenge Pass Rate < 10%，考慮升級為 Block |
| 攻擊特徵演化 | 分析已阻擋流量的特徵變化，偵測攻擊變體 |

Blocked Traffic Feedback Flow：

```text
CDN Edge Block
      │
      ▼
Security Event（Block）
      │
      ▼
Log Collector
      │
      ▼
Kafka Event Platform
      │
      ▼
Feedback Analysis
      │
      ├─ Block Count Trend 分析
      ├─ False Positive Signal 偵測
      ├─ Attack Pattern Evolution 追蹤
      └─ Policy Adjustment Decision
              │
              ▼
      Policy Update / Rollback / TTL Extension
```

#### Blocked Traffic Feedback 範例（概念）

```text
情境 1：攻擊仍在持續

Policy Active：Block IP 1.2.3.4
Block Count（過去 1 小時）：5000 次且持續增加
攻擊者行為：持續嘗試但被阻擋

決策：延長 TTL 或升級至 Subnet / ASN Level

---

情境 2：疑似誤判

Policy Active：Block Subnet 10.0.0.0/24
Block Count（過去 1 小時）：200 次
False Positive Report：正常使用者回報無法存取

決策：Rollback Policy，將 Subnet 加入 Allowlist

---

情境 3：Challenge 升級為 Block

Policy Active：Challenge ASN 12345
Challenge Pass Rate：3%（97% 失敗）
判斷：絕大多數為 Bot，非正常使用者

決策：升級為 Block ASN 12345
```

---

# Chapter 8 Log Processing Framework

## 8.1 Log Collection

所有安全事件皆經由 Log Collector 統一收集。

目的：

- 避免設備直接耦合
- 建立統一事件格式
- 提供集中分析能力

```text
CDN / WAF / LB / App / Auth / Infra
                 │
                 ▼
           Log Collector
                 │
                 ▼
        Kafka Event Platform
```

設計原則：

1. 來源系統不直接耦合分析引擎
2. Collector 負責收集與標準化入口
3. 分析與決策消費標準化事件，而非各設備私有格式

---

## 8.2 Log Correlation

不同來源的 Log 必須建立事件關聯。

建議統一透過：

- Request ID
- Trace ID
- Session ID
- Account ID

建立完整事件鏈。

| 關聯鍵 | 主要用途 |
|--------|----------|
| Request ID | 單一請求跨 CDN / LB / App 追蹤 |
| Trace ID | 分散式呼叫鏈與跨服務關聯 |
| Session ID | Session Abuse / 異常連線行為 |
| Account ID | Credential Stuffing / 帳號層風險關聯 |

> Blueprint 層只定義關聯鍵的角色，不定義欄位命名規範或儲存格式。

---

## 8.3 Log Classification

本架構將 Log 分為三類。

### Access Event

記錄所有正常請求。

例如：

- HTTP Request
- API Access
- Session Activity

### Security Event

記錄所有安全事件。

例如：

- WAF Block
- Bot Detection
- Rate Limit
- Authentication Failure

### System Event

記錄系統運作狀態。

例如：

- CPU
- Memory
- Database
- Cache
- Service Health

### 8.3.1 三類事件在閉環中的角色

| 類型 | Observe | Detect | Feedback |
|------|---------|--------|----------|
| Access Event | 建立流量與行為基線 | 發現異常使用模式 | 觀察封鎖後正常流量是否受影響 |
| Security Event | 記錄已知攔截與安全訊號 | 強化風險判斷 | 驗證 Rule Hit 與 Enforcement |
| System Event | 提供系統健康上下文 | 判斷攻擊是否造成資源衝擊 | 評估防禦動作對穩定性影響 |

---

## Milestone 2 結論

截至 Chapter 8，本 Blueprint 已確立：

1. 安全處理採 Event-Driven，六階段事件處理鏈完整可描述
2. 偵測採兩階段：Edge 已知規則 + 已放行流量行為分析
3. Closed Loop 以「放行後持續分析 → Policy 回寫 → Feedback 回流」為核心
4. Log Processing 定義收集解耦、關聯鍵與三類事件分類
5. Policy 細節（Framework / Lifecycle / TTL / Safety Guard / Policy DB）留待 Milestone 3

---

## Milestone Status

| Milestone | 內容 | 狀態 |
|-----------|------|------|
| Milestone 1 | Chapter 1～4 | ✅ Complete |
| Milestone 2 | Chapter 5～8 Event / Detection / Closed-Loop / Log Processing | ✅ Complete |
| Milestone 3 | Chapter 9～11 Adaptive Defense Decision Framework / Progressive Enforcement Lifecycle / Safety Guard | 🔲 In Progress |
| Milestone 4 | Chapter 12 + Appendix | 🔲 Planned |

---

# Chapter 9 Adaptive Defense Decision Framework

## 9.1 Framework Overview

Adaptive WAF 採用**多階段決策架構（Multi-stage Decision Framework）**，將即時分析、策略驗證、生命週期管理與回饋機制分離，以降低誤判風險並提高防禦效率。

本框架不直接依據單一 Log 或單一規則做封鎖，而是依據多個事件的關聯分析結果，逐步完成防禦決策。

```text
Security Event
      │
      ▼
Behavior Analysis
      │
      ▼
Risk Evaluation
      │
      ▼
Policy Generation
      │
      ▼
Policy Validation
      │
      ▼
Safety Guard
      │
      ▼
Policy Database
      │
      ▼
Policy Orchestrator
      │
      ▼
CDN/WAF API
```

### 9.1.1 決策鏈原則

| 階段 | 負責問題 | 不負責問題 |
|------|----------|------------|
| Behavior Analysis | 流量是否異常 | 是否封鎖 |
| Risk Evaluation | 異常是否構成風險 | 如何封鎖 |
| Policy Generation | 應產生何種防禦策略 | 能否上線 |
| Policy Validation | 策略是否合法與衝突 | API 配額是否足夠 |
| Safety Guard | 策略是否安全可下發 | 實際 Vendor 實作細節 |
| Policy Database | 策略狀態保存與管理 | CDN 同步機制 |
| Policy Orchestrator | 執行策略回寫與同步 | 策略決策 |

核心設計理念：

1. **決策與執行分離**
2. **多層閘門防止誤判**
3. **狀態與同步分離**
4. **Feedback 必須回流 Event Platform**

---

## 9.2 Decision Layer

Decision Layer 是整個 Blueprint 的核心。

它負責回答一個問題：

> **「是否需要建立新的防禦策略?」**

Decision Layer 不負責：

- 封包分析
- Log 收集
- WAF 規則執行

Decision Layer 只負責：

- 評估事件
- 判斷風險
- 決定是否建立 Policy

### 9.2.1 Decision 輸入與輸出

**輸入**

- Risk Event（來自 Risk Evaluation）
- 歷史 Policy 狀態（來自 Policy Database）
- 攻擊持續時間與頻率
- 系統影響程度

**輸出**

- Policy Decision（建立 / 更新 / 維持 / 解除）
- Policy Candidate（若決定建立新 Policy）

**不輸出**

- Vendor 專屬 Rule Syntax
- CDN API Request Payload

---

## 9.3 Policy Generator

Policy Generator 不直接建立 Vendor Rule。

它只負責建立：

> **Internal Security Policy**

例如：

```text
Login Abuse
↓
Temporary Rate Limit
```

或

```text
Bot Cluster
↓
Managed Challenge
```

Generator 只決定：

- 防禦目標（針對何種風險）
- 防禦方式（Block / Challenge / Rate Limit）
- 防禦範圍（IP / Subnet / ASN / Fingerprint / Session）

不決定：

- Cloudflare Rule
- AWS WAF Rule
- Akamai Rule

### 9.3.1 Policy Intent vs Vendor Rule

| 層級 | 負責範圍 | 範例 |
|------|----------|------|
| Policy Intent | 防禦意圖與策略類型 | "對來自 ASN 12345 的流量執行 Challenge" |
| Vendor Rule | 實際 CDN / WAF Rule 語法 | Cloudflare Firewall Rule JSON / AWS WAFv2 Rule Statement |

Policy Generator 產出 Policy Intent。

Policy Orchestrator 負責轉換為 Vendor Rule。

---

## 9.4 Policy Aggregation

Policy Aggregation 負責避免**策略爆炸（Policy Explosion）**。

例如 5000 個 IP 不應建立 5000 條 Rule。

應先進行 Aggregation：

```text
IP
↓
Subnet
↓
ASN
↓
Fingerprint
↓
Bot Cluster
```

最後選擇一個：

- 最有效
- 影響最小

的 Policy。

### 9.4.1 Aggregation 策略

| 方向 | 優點 | 風險 |
|------|------|------|
| IP → Subnet | 減少 Rule 數量 | 可能誤擋同 Subnet 正常流量 |
| IP → ASN | 更大範圍聚合 | ASN 覆蓋範圍過大，誤判風險高 |
| IP → Device Fingerprint | 可跨 IP 識別 | 需具備完整 Fingerprinting 能力 |
| IP → Bot Cluster | 行為特徵聚合 | 模型依賴度高 |

Aggregation 不應略過 Safety Guard。

即使聚合後也需經過影響範圍評估。

### 9.4.2 Aggregation 範例（概念）

```text
偵測結果：5000 個 IP 在 10 分鐘內對 /login 發起暴力嘗試

Aggregation 評估：
- 5000 IP 分散於 200 個 /24 Subnet
- 其中 150 個 Subnet 屬於同一 ASN
- 該 ASN 在正常流量中占比 < 0.1%

決策：
對該 ASN 執行 Challenge（而非 5000 條 IP Block）

生成 Policy Intent：
Target: ASN 12345
Action: Managed Challenge
Scope: Path /login
TTL: 1 Day
```

---

## 9.5 Policy Validator

Generator 產生 Policy 並不能直接 Deploy。

還要經過 Validator。

主要確認：

- 是否已有相同 Policy
- 是否與現有規則衝突
- 是否影響 Allowlist
- 是否符合安全策略

Validator 不決定封鎖。

只確認：

> **是否可以部署。**

### 9.5.1 Validator 檢查項目

| 檢查項目 | 目的 |
|----------|------|
| Duplicate Check | 避免重複建立相同 Policy |
| Conflict Check | 避免與既有 Policy 互斥（例如同時 Block 與 Allow） |
| Allowlist Check | 避免誤擋已知白名單 IP / ASN / Service |
| Scope Check | 確認 Policy 影響範圍在可接受範圍內 |
| Syntax Check | 驗證 Policy Intent 語法完整性 |

Validator 產出：

- Validation Pass（可進入 Safety Guard）
- Validation Failed（拒絕並記錄原因）

---

## 9.6 Safety Guard

這是 Blueprint 的重點章節。

Safety Guard 負責保護的不是網站，而是：

> **整個防禦系統。**

例如：

- API Quota
- Rule Quota
- Blast Radius
- Circuit Breaker
- Allowlist
- Duplicate Rule
- Rollback

全部放這裡。

### 9.6.1 Safety Guard 職責

| 守護類型 | 說明 |
|----------|------|
| API Quota Guard | 避免超過 CDN / WAF API 呼叫次數限制 |
| Rule Quota Guard | 避免超過單一 Account / Zone 的 Rule 數量上限 |
| Blast Radius Guard | 避免單一 Policy 影響過大比例流量 |
| Circuit Breaker | 若短時間內大量 Policy 建立失敗，暫停 Orchestrator |
| Allowlist Enforcement | 強制檢查 Policy 是否影響已知正常服務 |
| Duplicate Prevention | 避免相同 Policy 重複下發 |
| Rollback Capability | 保留 Policy 退回與快速解除能力 |

### 9.6.2 Blast Radius 範例（概念）

```text
候選 Policy：
Block ASN 12345

Safety Guard 評估：
- 該 ASN 過去 24 小時占總流量 15%
- Blast Radius Threshold 設為 5%

結果：
Policy Rejected by Safety Guard — Blast Radius 過大
建議：改用 Challenge 或縮小 Scope（例如僅針對特定 Path）
```

### 9.6.3 Circuit Breaker 範例（概念）

```text
情境：
過去 10 分鐘內有 20 條 Policy 嘗試下發至 CDN API
其中 15 條回傳 API Error（例如 Rate Limit / Syntax Error）

Circuit Breaker 觸發：
暫停 Policy Orchestrator 5 分鐘
向 Monitoring 發送告警
人工檢查後可手動恢復
```

---

## 9.7 Policy Database

這章不介紹 Table。

只介紹保存什麼。

Policy Database 保存：

- 目前狀態（Active / Expired / Suspended / Rollback）
- TTL（生效時間與到期時間）
- Rule History（建立時間、更新時間、退役時間）
- Rule Hit（命中次數與最後命中時間）
- Offense Count（累犯次數，用於 Progressive TTL）
- Vendor Rule ID（對應 CDN / WAF 的 Rule ID，由 Orchestrator 回填）
- Manual Override（人工解除或延長標記）

### 9.7.1 狀態機（概念）

```text
Policy Candidate
      │
      ▼
   Validated
      │
      ▼
Safety Guard Pass
      │
      ▼
    Active
      │
      ├──► TTL Expired ──► Retired
      ├──► Manual Override ──► Suspended
      └──► Offense Again ──► TTL Extended（Progressive）
```

### 9.7.2 狀態欄位用途

| 欄位 | 用途 |
|------|------|
| 目前狀態 | 作為 Policy 狀態的 Single Source of Truth |
| TTL | 支援 Progressive Enforcement Lifecycle（Chapter 10） |
| Rule Hit | Feedback 回流後更新，用於驗證 Policy 有效性 |
| Offense Count | 支援 N+1 Progressive TTL（再犯則延長 TTL） |
| Vendor Rule ID | 供 Orchestrator Rollback 或更新使用 |
| Manual Override | 支援人工介入與 False Positive Handling |

---

## 9.8 Policy Orchestrator

這章不介紹 API。

只介紹角色。

Policy Orchestrator 負責：

- 建立 Rule
- 更新 Rule
- 刪除 Rule
- TTL 到期
- Rule Rollback
- Vendor 同步

不負責：

- Policy 決策
- Risk 判斷
- Safety Guard 檢查

### 9.8.1 Orchestrator 責任範圍

| 負責 | 不負責 |
|------|--------|
| 將 Policy Intent 轉換為 Vendor Rule | 決定是否建立 Policy |
| 呼叫 CDN / WAF API | 驗證 Policy 合法性（已由 Validator 完成） |
| 回填 Vendor Rule ID 至 Policy Database | 評估 Blast Radius（已由 Safety Guard 完成） |
| 管理 Rule 生命週期（建立 / 更新 / 刪除） | 判斷 Policy 是否有效（由 Feedback 驗證） |
| 執行 TTL 到期後的 Rule 刪除 | 解讀 Risk Event |

### 9.8.2 Orchestrator 流程（概念）

```text
Policy Database（Active）
        │
        ▼
Orchestrator 讀取待同步 Policy
        │
        ▼
轉換為 Vendor Rule（Cloudflare / AWS / Akamai）
        │
        ▼
呼叫 CDN / WAF API
        │
        ▼
API 回傳 Rule ID
        │
        ▼
回填 Vendor Rule ID 至 Policy Database
        │
        ▼
Policy 狀態更新為 Active（已同步）
```

若 API 呼叫失敗：

```text
API Error
    │
    ▼
記錄失敗原因
    │
    ▼
Policy 狀態標記為 Sync Failed
    │
    ▼
Retry 或觸發 Circuit Breaker
```

### 9.8.3 API Rate Limit Handling

CDN / WAF API 通常有呼叫次數限制，在大規模攻擊時可能成為瓶頸。

| CDN Provider | API Rate Limit |
|--------------|----------------|
| Cloudflare | 1200 requests / 5 分鐘（免費版更低） |
| AWS WAF | 5 TPS (Transactions Per Second) |
| Akamai | 依產品與合約而異 |

當 API Rate Limit 即將觸發時，Orchestrator 採用以下機制：

| 機制 | 說明 |
|------|------|
| Policy Batching | 累積多個 Policy 後批次回寫（例如每 10 秒一批），減少 API 呼叫次數 |
| Priority Queue | 高風險 Policy 優先回寫（例如正在攻擊的 IP 優先於歷史累犯） |
| Async Queue | 非緊急 Policy 進入非同步佇列，避免阻塞關鍵路徑 |
| Degraded Mode | API 完全不可用時，改為 Log-only Mode，保留決策但不回寫 |
| API Quota Monitoring | 持續監控剩餘 API 配額，接近上限時主動降低回寫頻率 |

#### Priority Queue 範例（概念）

```text
待部署 Policy：
1. Block IP 1.2.3.4（正在攻擊，過去 1 分鐘 1000 次請求）
2. Block IP 5.6.7.8（歷史累犯，目前無流量）
3. Challenge ASN 12345（疑似 Bot，風險中等）

Priority 計算：
- 正在攻擊 + 高風險 → Priority 1
- 歷史累犯 + 目前無流量 → Priority 3
- 疑似異常 + 風險中等 → Priority 2

部署順序：IP 1.2.3.4 → ASN 12345 → IP 5.6.7.8
```

#### Degraded Mode 範例（概念）

```text
情境：CDN API 連續失敗 10 次，Circuit Breaker 觸發

Degraded Mode 行為：
1. 停止呼叫 CDN API
2. 所有 Policy 仍正常產生並寫入 Policy DB
3. Policy 狀態標記為 "Pending Sync"
4. 產生告警通知 SOC
5. 每 5 分鐘嘗試恢復（Health Check）
6. API 恢復後，批次同步 Pending Policy
```

---

## 9.9 Policy Feedback

這章是很多產品沒有的。

Rule Deploy 後：

```text
Rule Deploy
    ↓
CDN Edge Enforcement
    ↓
Rule Hit
    ↓
Kafka Event Platform
    ↓
Feedback Analysis
    ↓
Decision Adjustment
```

形成真正 Closed Loop。

### 9.9.1 Feedback 類型與用途

| Feedback 類型 | 來源 | 用途 |
|---------------|------|------|
| Rule Hit Count | CDN / WAF Security Log | 驗證 Policy 是否命中預期攻擊 |
| Challenge Pass Rate | CDN Challenge Result | 評估 Challenge 策略誤判風險 |
| Traffic Trend | CDN Access Log | 觀察封鎖後流量變化 |
| False Positive Report | Manual / Monitoring | 人工標記誤判並調整 Allowlist |

### 9.9.2 Feedback 閉環範例（概念）

```text
情境 1：Policy 有效

Policy Active：Block ASN 12345
Rule Hit：過去 1 小時命中 5000 次
Traffic Trend：攻擊流量下降 95%

結論：Policy 有效，維持至 TTL 到期

---

情境 2：Policy 無效

Policy Active：Challenge IP 1.2.3.4
Rule Hit：過去 1 小時命中 0 次
Traffic Trend：無變化

結論：攻擊可能已停止或改用其他 IP，提前退役 Policy

---

情境 3：疑似誤判

Policy Active：Block Subnet 10.0.0.0/24
Rule Hit：過去 1 小時命中 200 次
False Positive Report：正常用戶回報無法存取

結論：Rollback Policy，將 Subnet 加入 Allowlist，調整 Aggregation 策略
```

---

## 9.10 Chapter 9 Summary

Chapter 9 定義了完整的 Adaptive Defense Decision Framework：

| 元件 | 核心職責 |
|------|----------|
| Decision Layer | 判斷是否需要建立 Policy |
| Policy Generator | 產生 Policy Intent（不含 Vendor Rule） |
| Policy Aggregation | 避免策略爆炸，選擇最有效且影響最小的範圍 |
| Policy Validator | 驗證 Policy 合法性與衝突 |
| Safety Guard | 保護防禦系統本身（API Quota / Blast Radius / Circuit Breaker） |
| Policy Database | 保存 Policy 狀態與生命週期 |
| Policy Orchestrator | 執行 Vendor Rule 同步與管理 |
| Policy Feedback | Rule Hit 與效果回流 Event Platform，形成閉環 |

核心流程圖：

```text
Risk Event
      │
      ▼
Policy Generator
      │
      ▼
Aggregation
      │
      ▼
Validator
      │
      ▼
Safety Guard
      │
      ▼
Policy DB
      │
      ▼
Orchestrator
      │
      ▼
CDN API
      │
      ▼
Edge Protection
      │
      ▼
Rule Hit
      │
      ▼
Feedback to Event Platform
```

截至 Chapter 9，Decision Framework 已完整定義。

---

# Chapter 10 Progressive Enforcement Lifecycle

## 10.1 Overview

Adaptive WAF 採用 **Progressive Enforcement（漸進式防禦）** 作為策略生命週期管理方式。

不同於傳統 WAF 採用固定封鎖時間，本架構會依據歷史異常行為，自動調整封鎖期間與防禦策略。

防禦策略不以永久封鎖為目標，而是透過持續觀察、逐步升級及自動解除的方式，降低誤判對正常使用者的影響。

### 10.1.1 設計理念

| 傳統 WAF Enforcement | Progressive Enforcement |
|----------------------|-------------------------|
| 固定封鎖時間（例如永久或 30 天） | 依 Offense Count 漸進延長 |
| 到期後立即解除，無記憶 | 保留 Offense History，再犯則延長 |
| 封鎖即結束，無持續觀察 | 封鎖後仍持續收集 Feedback |
| 解除需人工介入 | TTL 到期自動解除 + 長期無再犯自動 Reset |

---

## 10.2 Defense Lifecycle

每一個 Policy 都具有完整生命週期。

```text
Attack Event
      │
      ▼
Detection
      │
      ▼
Risk Evaluation
      │
      ▼
Policy Creation
      │
      ▼
Policy Deployment
      │
      ▼
Policy Enforcement
      │
      ▼
Feedback Collection
      │
      ▼
Policy Update / Extension / Early Retirement
      │
      ▼
Policy Expiration
```

每個階段均會產生對應事件，供後續分析與策略調整。

### 10.2.1 生命週期階段說明

| 階段 | 說明 |
|------|------|
| Detection | 行為分析偵測到異常 |
| Risk Evaluation | 確認異常構成風險 |
| Policy Creation | 產生 Policy Intent 並通過 Validator + Safety Guard |
| Policy Deployment | Policy Orchestrator 回寫至 CDN / WAF |
| Policy Enforcement | Edge 開始執行封鎖 / Challenge |
| Feedback Collection | 持續收集 Rule Hit / Challenge Result / Traffic Trend |
| Policy Update | 依 Feedback 決定延長 / 提前退役 / 維持 |
| Policy Expiration | TTL 到期，自動解除 Rule |

---

## 10.3 Progressive TTL

Policy 不採固定封鎖方式，而採 **Progressive TTL**。

封鎖期間依據歷史異常次數（Offense Count）逐步增加。

| Offense Count | Block Duration |
|---------------|----------------|
| 0 (首次) | 1 Day |
| 1 | 2 Days |
| 2 | 3 Days |
| 3 | 4 Days |
| ... | ... |
| ≥29 | 30 Days (上限) |

Progressive TTL 的目的：

- 降低誤判影響
- 避免永久封鎖
- 提供異常主體改善機會
- 降低 ISP Dynamic IP Pool 的影響

### 10.3.1 Progressive TTL 範例（概念）

```text
事件 1：IP 1.2.3.4 對 /login 發起暴力攻擊

Policy Created:
- Target: IP 1.2.3.4
- Action: Block
- Offense Count: 0
- TTL: 1 Day

1 Day 後 Policy 自動到期

---

事件 2（5 天後）：同一 IP 再次發起攻擊

Policy Re-created:
- Target: IP 1.2.3.4
- Action: Block
- Offense Count: 1
- TTL: 2 Days

2 Days 後 Policy 自動到期

---

事件 3（3 天後）：同一 IP 第三次攻擊

Policy Re-created:
- Target: IP 1.2.3.4
- Action: Block
- Offense Count: 2
- TTL: 3 Days
```

---

## 10.4 Offense Count Reset

若異常主體長時間未再發生異常，Policy DB 將自動重置 Offense Count。

Reset 條件：

```text
No New Offense for 30 Days
        ↓
Reset Offense Count to 0
        ↓
下次異常回到 1 Day TTL
```

此設計避免正常使用者受到久遠歷史封鎖影響。

### 10.4.1 Reset 範例（概念）

```text
IP 1.2.3.4 歷史記錄：

- 2026-01-01：首次異常，Offense Count = 0，TTL = 1 Day
- 2026-01-05：再次異常，Offense Count = 1，TTL = 2 Days
- 2026-01-10：再次異常，Offense Count = 2，TTL = 3 Days

（之後 30 天無異常）

- 2026-02-10：系統自動 Reset Offense Count = 0

若 2026-02-15 再次異常：
- Offense Count = 0（已 Reset）
- TTL = 1 Day
```

---

## 10.5 Rule Hit Feedback

很多架構忽略這一步。

本架構中，即使 Rule 已部署至 CDN，仍持續收集：

- Rule Hit Count
- Challenge Success Rate
- Challenge Failure Rate
- Block Count
- Traffic Trend

作為下一輪 Decision 的依據。

流程如下：

```text
CDN Edge Rule
      │
      ▼
Rule Hit Event
      │
      ▼
Log Collector
      │
      ▼
Kafka Event Platform
      │
      ▼
Feedback Analysis
      │
      ▼
Policy DB Update
```

### 10.5.1 Feedback 驅動的決策調整

| Feedback 情境 | 系統反應 |
|---------------|----------|
| Rule Hit 持續增加 | 考慮延長 TTL 或升級防禦等級 |
| Rule Hit 為 0 | 攻擊可能已停止，考慮提前退役 Policy |
| Challenge Pass Rate 過高 | 疑似誤判，調整 Allowlist 或降級為 Log-only |
| Traffic Trend 正常流量受影響 | 觸發 False Positive 處理流程 |

---

## 10.6 Policy Extension

若 Policy 尚未到期，但 Rule Hit 持續增加，系統可重新評估是否延長 TTL。

例如：

```text
Policy Status:
- TTL Remaining: 12 Hours
- Rule Hit (past 1 hour): 500 次且持續增加

Risk Re-Evaluation:
- 攻擊仍在持續
- 系統資源仍受影響

Decision:
- 延長 TTL 至原始 TTL 的 2 倍
- 或直接升級至下一級 Offense Count 的 TTL
```

避免攻擊者等待 Policy 到期後再次攻擊。

---

## 10.7 Policy Early Retirement

若 Policy 生效後，Rule Hit 為 0 且流量已恢復正常，系統可提前退役 Policy。

```text
Policy Status:
- TTL Remaining: 18 Hours
- Rule Hit (past 6 hours): 0

Feedback Analysis:
- 攻擊已停止
- 流量已恢復正常基線

Decision:
- 提前退役 Policy
- 保留歷史記錄（Offense Count 不變）
```

---

## 10.8 Policy Expiration

所有 Temporary Policy 到期後，Policy Orchestrator 將：

1. 更新 Policy Status 為 Expired
2. 呼叫 Vendor API 刪除 Rule
3. 移除 Edge Policy
4. 保留歷史紀錄（供 Offense Count 與 Reset 判斷使用）

不保留永久封鎖。

### 10.8.1 Expiration 流程（概念）

```text
Policy TTL Expired
        │
        ▼
Policy Orchestrator 觸發
        │
        ▼
呼叫 CDN API 刪除 Rule
        │
        ▼
Policy DB Status 更新為 Expired
        │
        ▼
保留 Offense History
```

---

## 10.9 Manual Override

SOC 人員可手動介入 Policy 生命週期。

包括：

- 提前解除（例如誤判）
- 延長 TTL（例如攻擊持續）
- 強制封鎖（例如已確認惡意）
- Ignore Event（例如已知測試流量）

所有 Manual Action 皆寫入 Audit Log。

### 10.9.1 Manual Override 範例（概念）

```text
情境：正常使用者回報無法存取

SOC 調查：
- Policy: Block IP 1.2.3.4
- Rule Hit: 200 次
- 用戶回報：公司 NAT Gateway

Action:
- Manual Override: 提前解除 Policy
- 將 IP 1.2.3.4 加入 Allowlist
- Audit Log 記錄操作人員與原因
```

---

## 10.10 Lifecycle Summary

完整 Defense Lifecycle：

```text
Attack
      │
      ▼
Detect
      │
      ▼
Evaluate
      │
      ▼
Deploy
      │
      ▼
Observe
      │
      ▼
Feedback
      │
      ├─ Extension (攻擊持續)
      ├─ Early Retirement (攻擊停止)
      └─ Maintain (維持至 TTL 到期)
              │
              ▼
           Expire
              │
              ▼
      Offense History Retained
              │
              ├─ 30 Days No Offense → Reset
              └─ Re-offense → Progressive TTL (N+1)
```

---

# Chapter 11 Safety Guard & Governance

## 11.1 Purpose

Safety Guard 負責保護整個自動化防禦流程，避免因策略誤判、規則過量或 API 濫用造成服務中斷。

它並非用來阻擋攻擊，而是用來保護防禦系統本身。

### 11.1.1 為何需要 Safety Guard

| 風險情境 | 若無 Safety Guard 可能後果 |
|----------|----------------------------|
| 單一 ASN 占總流量 50% | 誤擋導致一半用戶無法存取 |
| 短時間內建立 1000 條 Rule | 超過 CDN Rule Quota，導致後續 Rule 無法建立 |
| API 呼叫頻率過高 | CDN API Rate Limit，影響其他系統 |
| Policy 與 Allowlist 衝突 | 誤擋關鍵服務（例如 Payment Gateway） |
| Policy 誤判且無 Rollback | 影響擴大且無法快速恢復 |

---

## 11.2 Protection Scope

Safety Guard 保護的對象包括：

- Policy Generator
- Policy Orchestrator
- CDN / WAF API
- Policy DB
- Rule Repository

確保所有自動產生的 Policy 在部署前皆經過一致性的安全檢查。

---

## 11.3 Core Safety Controls

本架構建議至少包含以下控制機制。

| 控制項 | 目的 |
|--------|------|
| Allowlist Enforcement | 保護關鍵來源不被誤封 |
| API Quota Protection | 避免 API 呼叫超出限制 |
| Rule Quota Protection | 控制 Rule 數量，避免資源耗盡 |
| Blast Radius Analysis | 評估新 Policy 的影響範圍 |
| Duplicate Detection | 避免重複建立相同 Rule |
| Conflict Check | 檢查新舊 Rule 是否衝突 |
| Manual Approval Gate | 高風險策略轉人工審核 |
| Rollback Capability | 快速回復至前一版本 |

---

## 11.4 Allowlist Enforcement

所有通過 Policy Generator 的策略，必須先與 Allowlist 比對。

若 Policy 影響 Allowlist 內的 IP / Subnet / ASN / Domain，則：

1. 拒絕建立 Policy
2. 記錄告警
3. 通知 SOC

Allowlist 範例：

- 公司 Office IP
- Payment Gateway IP
- CDN Origin IP
- Monitoring Service IP
- Known Partner ASN

---

## 11.5 Blast Radius Analysis

在 Policy 部署前，Safety Guard 需評估影響範圍。

| Policy Target | Blast Radius 計算方式 |
|---------------|------------------------|
| Single IP | 過去 24 小時該 IP 流量占比 |
| Subnet | 過去 24 小時該 Subnet 流量占比 |
| ASN | 過去 24 小時該 ASN 流量占比 |
| Path | 過去 24 小時該 Path 流量占比 |

若超過預設門檻（例如 5%），則拒絕部署或轉人工審核。

### 11.5.1 Blast Radius 範例（概念）

```text
候選 Policy:
- Target: ASN 12345
- Action: Block

Safety Guard 評估:
- 該 ASN 過去 24 小時占總流量 15%
- Blast Radius Threshold = 5%

結果:
Policy Rejected — Blast Radius 過大

建議:
- 改用 Challenge（而非 Block）
- 或縮小 Scope（例如僅針對特定 Path）
```

---

## 11.6 API Quota Protection

CDN / WAF API 通常有呼叫次數限制。

Safety Guard 需追蹤：

- 當前 API 呼叫次數
- 剩餘配額
- API 呼叫失敗率

若接近配額上限，則暫停自動部署，避免影響其他系統。

---

## 11.7 Rule Quota Protection

CDN / WAF 對單一 Account / Zone 的 Rule 數量有上限（例如 Cloudflare Free Plan 最多 5 條 Firewall Rule）。

Safety Guard 需確保：

1. 目前 Active Rule 數量
2. 即將建立的 Rule 數量
3. 是否超過配額

若即將超過配額，則：

- 拒絕建立新 Rule
- 或自動退役低優先級 / 無 Hit 的 Rule

---

## 11.8 Circuit Breaker

當系統偵測到異常情況時，可暫停自動回寫。

觸發條件：

- 短時間內 Policy 數量異常增加
- API 失敗率持續升高
- Rule 建立速度超過安全門檻
- 新策略 Blast Radius 異常

啟動後：

```text
Pause Policy Deployment
        ↓
Generate Alert
        ↓
Wait for SOC Review
        ↓
Manual Resume or Rollback
```

### 11.8.1 Circuit Breaker 範例（概念）

```text
情境：
- 過去 10 分鐘內有 20 條 Policy 嘗試下發至 CDN API
- 其中 15 條回傳 API Error（例如 Rate Limit / Syntax Error）

Circuit Breaker 觸發：
- 暫停 Policy Orchestrator 5 分鐘
- 向 Monitoring 發送告警
- 人工檢查後可手動恢復
```

---

## 11.9 Rollback Capability

所有已部署的 Policy 必須具備快速 Rollback 能力。

Rollback 觸發條件：

- 人工判斷為誤判
- False Positive Report 數量超過門檻
- 正常流量下降超過預期

Rollback 流程：

```text
Rollback Triggered
        ↓
讀取 Policy History
        ↓
呼叫 CDN API 刪除 Rule
        ↓
Policy Status 更新為 Rollback
        ↓
Audit Log 記錄
```

---

## 11.10 Governance

所有策略生命週期均需保留完整管理紀錄。

包含：

- 建立時間
- 更新時間
- 部署狀態
- TTL
- Manual Override
- Rule Hit
- Expiration
- Audit Log

此資訊可提供後續稽核、事件調查與策略優化使用。

### 11.10.1 Audit Log 必要欄位

| 欄位 | 用途 |
|------|------|
| Timestamp | 事件發生時間 |
| Action | Policy Created / Updated / Deployed / Expired / Rollback |
| Operator | System / Manual (若為人工操作則記錄帳號) |
| Policy ID | 關聯的 Policy |
| Reason | 操作原因（人工必填） |
| Result | Success / Failed |

---

## Milestone 3 結論

截至 Chapter 11，本 Blueprint 已完成核心架構定義：

| Chapter | 內容 | 狀態 |
|---------|------|------|
| 1～4 | 文件資訊 + 系統架構 + 元件 + Log Framework | ✅ Complete |
| 5～8 | Event Flow + Detection + Closed-Loop + Log Processing | ✅ Complete |
| 9 | Adaptive Defense Decision Framework | ✅ Complete |
| 10 | Progressive Enforcement Lifecycle | ✅ Complete |
| 11 | Safety Guard & Governance | ✅ Complete |

---

# Chapter 12 Operational Flow

## 12.1 Overview

Adaptive WAF 採用持續監控與事件驅動的方式運作。

所有安全事件均依循相同流程進行處理，無需 SOC 人工逐一建立 Rule。

本章定義 SOC 日常作業流程（Operation Flow），而非 SOP 或 Runbook，保持 Blueprint 層級定位。

---

## 12.2 Daily Operation

Adaptive WAF 的日常運作可分為四個主要循環：

```text
Traffic
    │
    ▼
Event Collection
    │
    ▼
Event Analysis
    │
    ▼
Risk Evaluation
    │
    ▼
Policy Decision
    │
    ▼
Policy Deployment
    │
    ▼
Rule Monitoring
    │
    ▼
Feedback
```

### 12.2.1 SOC 主要工作

SOC 不需要人工逐一建立 Rule。

主要工作為：

- 監控系統狀態
- Review 高風險事件
- 處理誤判（False Positive）
- 調整防禦策略（Policy Tuning）
- 維護 Allowlist

---

## 12.3 Daily Workflow

每日作業可分為四個循環。

### Cycle 1：Event Monitoring

持續收集與監控：

- CDN Event
- WAF Event
- Authentication Event
- Application Event
- Infrastructure Event

確認是否有新的異常事件。

SOC 主要檢視：

- 高風險事件告警
- 異常流量趨勢
- 系統健康狀態

---

### Cycle 2：Policy Review

確認：

- 新建立 Policy
- Rule Hit Count
- Rule Effectiveness
- False Positive Report

確認是否需要調整。

SOC 主要判斷：

- Policy 是否有效（Rule Hit > 0）
- 是否有誤判報告
- 是否需要人工介入

---

### Cycle 3：Rule Maintenance

持續維護：

- Temporary Rule（檢視 TTL 與 Offense Count）
- Expired Rule（確認是否需要重新啟用）
- Manual Rule（人工建立的規則）
- Exception Rule（Allowlist / Whitelist）

確保 Rule 維持最佳狀態。

---

### Cycle 4：Feedback Analysis

分析：

- 是否仍有攻擊持續
- 是否需要延長 TTL
- 是否需降低防禦層級（例如 Block → Challenge）
- 是否需解除 Rule

形成每日循環。

---

## 12.4 Operation Flow

完整 Operation Flow：

```text
Traffic Ingress
      │
      ▼
Collect (Log Collector)
      │
      ▼
Analyze (Flink / Risk Engine)
      │
      ▼
Evaluate (Risk Evaluation)
      │
      ▼
Deploy (Policy Orchestrator)
      │
      ▼
Observe (Rule Monitoring)
      │
      ▼
Adjust (Policy Update / Extension / Early Retirement)
      │
      ▼
Release (TTL Expired / Manual Override)
```

---

## 12.5 Exception Handling

若系統發現以下異常：

- Rule 建立異常
- API Failure
- Rule Conflict
- Circuit Breaker 觸發
- Blast Radius 超過門檻

則停止自動部署，交由 SOC 人工確認。

### 12.5.1 Exception Handling Flow

```text
Exception Detected
        │
        ▼
Pause Auto Deployment
        │
        ▼
Generate Alert
        │
        ▼
SOC Review
        │
        ├─ Approve → Resume Auto Deployment
        ├─ Reject → Rollback Policy
        └─ Adjust → Modify Policy & Re-deploy
```

---

## 12.6 Manual Intervention

SOC 可於以下情境進行人工介入：

| 情境 | 動作 |
|------|------|
| 誤判（False Positive） | Manual Override：提前解除 + 加入 Allowlist |
| 攻擊持續且嚴重 | Manual Extension：延長 TTL 或升級防禦等級 |
| 已確認惡意 | Manual Block：強制永久封鎖（非系統自動） |
| 測試流量 | Ignore Event：標記為已知測試，不納入分析 |

所有 Manual Action 皆寫入 Audit Log。

---

## 12.7 Chapter 12 Summary

Adaptive WAF 並非一次性的防禦，而是持續循環運作。

所有事件皆持續被監控、分析、調整與回饋，形成完整的 Closed Loop Defense。

SOC 的角色從「人工建立規則」轉變為「監控與調校自動化防禦系統」。

---

# Appendix A — Log Mapping

本表定義各來源 Log 在 Adaptive WAF 架構中的用途與消費者。

| Log Source | 主要用途 | 消費階段 |
|------------|----------|----------|
| CDN Access Log | 流量來源與分布 | Detection / Behavior Analysis |
| WAF Security Log | Security Event 與既有規則命中 | Detection / Risk Evaluation |
| Load Balancer Log | 連線與服務負載 | Behavior Analysis |
| Application Log | Business Event 與 API 異常 | Risk Evaluation |
| Authentication Log | 登入、驗證與 Session | Risk Evaluation |
| Database Log | 資源使用與異常查詢 | Validation / False Positive Check |
| Infrastructure Metrics | 系統健康與資源衝擊 | Decision / Blast Radius Analysis |

---

# Appendix B — Policy Mapping

本表定義不同攻擊類型對應的偵測方式與建議 Policy。

| Attack Type | Detection Method | Recommended Policy |
|-------------|------------------|-------------------|
| Layer 7 DDoS | Behavior Analysis（Request Frequency） | Rate Limit |
| Login Abuse | Risk Evaluation（Failed Login Pattern） | Challenge |
| Bot Traffic | Behavior Analysis（Fingerprint / UA） | Managed Challenge |
| API Abuse | Risk Evaluation（API Usage Pattern） | Temporary Block |
| Cache Bypass | Behavior Analysis（Cache-Control Header） | Rate Limit |
| Session Abuse | Session Analysis（Session Hijack Pattern） | Challenge |
| Credential Stuffing | Login Analysis（Credential Pair） | Temporary Block |

> 註：Policy 選擇依風險程度與業務影響決定，本表僅供參考。

---

# Appendix C — Progressive TTL Flow

Progressive TTL 視覺化流程。

```text
第一次異常
    │
    ▼
Block 1 Day
    │
    ▼
TTL 到期自動解除
    │
    │
    ├─────► 30 天內無再犯 ──► Reset Offense Count
    │
    └─────► 再次異常
                │
                ▼
           Block 2 Days
                │
                ▼
           TTL 到期自動解除
                │
                │
                ├─────► 30 天內無再犯 ──► Reset Offense Count
                │
                └─────► 再次異常
                            │
                            ▼
                       Block 3 Days
                            │
                            ▼
                          ……
                            │
                            ▼
                    Block 30 Days (上限)
```

---

# Appendix D — Closed Loop Summary

Adaptive WAF Closed Loop 完整流程總結。

```text
Attack Traffic
      │
      ▼
CDN Existing Rule
      │
      ├─ 命中 ──► Edge Block ──► Security Event ──► Kafka
      │
      └─ 未命中 ──► Allowed Traffic
                        │
                        ▼
                   Application
                        │
                        ▼
                   Log Collector
                        │
                        ▼
                 Kafka Event Platform
                        │
                        ▼
              Behavior Analysis (Flink / CEP)
                        │
                        ▼
                 Risk Evaluation
                        │
                        ▼
                 Policy Decision
                        │
                        ▼
                 Policy Generator
                        │
                        ▼
                 Policy Validator
                        │
                        ▼
                   Safety Guard
                        │
                        ▼
                   Policy DB
                        │
                        ▼
                Policy Orchestrator
                        │
                        ▼
                   CDN / WAF API
                        │
                        ▼
               Edge Policy Synchronization
                        │
                        ▼
                 New Rule Active
                        │
                        ▼
                   Rule Hit Event
                        │
                        ▼
                 Feedback to Kafka
                        │
                        └──────► Policy Update / Extension / Early Retirement
```

---

# Appendix E — Glossary

| 名稱 | 說明 |
|------|------|
| CDN | Content Delivery Network，內容傳遞網路 |
| WAF | Web Application Firewall，網頁應用程式防火牆 |
| CEP | Complex Event Processing，複雜事件處理 |
| Risk Event | 經行為分析與風險評估後的安全事件 |
| Policy | 系統自動產生的防禦策略（非 Vendor Rule） |
| Policy Intent | Policy 的防禦意圖（不含 Vendor 專屬語法） |
| Vendor Rule | CDN / WAF 實際執行的規則（例如 Cloudflare Rule） |
| Rule Hit | Policy 被命中的事件 |
| Progressive TTL | 漸進式封鎖生命週期（依 Offense Count 遞增） |
| Offense Count | 累犯次數，用於 Progressive TTL 計算 |
| Safety Guard | 防止誤判及系統自我保護機制 |
| Blast Radius | Policy 影響範圍（例如占總流量百分比） |
| Circuit Breaker | 異常時暫停自動部署的保護機制 |
| Closed Loop | 偵測、分析、回寫、回饋的完整循環 |
| Feedback | Rule Hit 與效果回流 Event Platform |
| Manual Override | 人工介入 Policy 生命週期（提前解除 / 延長） |
| Allowlist | 白名單，不受自動防禦影響的來源 |
| False Positive | 誤判，正常流量被誤認為攻擊 |
| Policy Aggregation | 策略聚合（例如 IP → Subnet → ASN） |

---

# V1.2 Draft 1 完成聲明

本文件已完成 **Adaptive WAF Closed-Loop Defense Blueprint V1.2 Draft 1** 所有章節：

| Milestone | 內容 | 狀態 |
|-----------|------|------|
| Milestone 1 | Chapter 1～4 | ✅ Complete |
| Milestone 2 | Chapter 5～8 | ✅ Complete |
| Milestone 3 | Chapter 9～11 | ✅ Complete |
| Milestone 4 | Chapter 12 + Appendix | ✅ Complete |

---

## 文件特性

本 Blueprint 具備以下特性：

1. ✅ **Architecture Focus**：聚焦架構、流程與元件責任，不涉及實作細節
2. ✅ **Vendor Agnostic**：不綁定特定 CDN / WAF / Event Platform
3. ✅ **Closed Loop**：完整定義偵測 → 決策 → 回寫 → 回饋循環
4. ✅ **Progressive Enforcement**：N+1 TTL、Offense Count Reset、Feedback 驅動生命週期
5. ✅ **Safety Guard**：保護防禦系統本身（Blast Radius / API Quota / Circuit Breaker）
6. ✅ **Governance**：完整 Audit Log 與稽核追蹤
7. ✅ **Operational Flow**：定義 SOC 日常作業循環

---

## 適用場景

- Architecture Review
- Security Architecture Design
- Platform Engineering Planning
- SOC Operation Framework
- Vendor Selection Criteria
- Detailed Design 前置基礎

---

## 後續建議

1. **版面優化**：調整排版與視覺呈現
2. **圖形化**：將關鍵流程轉為更直觀的圖表
3. **Case Study**：加入具體情境範例（Optional）
4. **Vendor Mapping**：對應主流 CDN / WAF 產品（Optional，建議獨立文件）

---

**V1.2 Draft 1 正式完成。**

本文件可作為 Adaptive WAF Closed-Loop Defense 的正式架構藍圖，供後續詳細設計、實作規劃與系統建置使用。

---

*End of Adaptive WAF Closed-Loop Defense Blueprint V1.2 Draft 1*
