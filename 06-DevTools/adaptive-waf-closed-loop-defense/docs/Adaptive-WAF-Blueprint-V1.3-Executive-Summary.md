# Adaptive WAF Closed-Loop Defense Blueprint
# V1.3 Executive Summary

| 欄位 | 內容 |
|------|------|
| **Document Type** | Architecture Blueprint - Executive Summary |
| **Project Name** | Adaptive WAF Closed-Loop Defense |
| **Version** | V1.3 Executive Summary |
| **Target Audience** | CTO / CISO / Security Architect / Architecture Review |
| **Reading Time** | 30 minutes |
| **Full Version** | See V1.2.1-Full-Blueprint.md (2,750 lines) |

---

## Document Purpose

本文件為 **Adaptive WAF Closed-Loop Defense Blueprint** 的執行摘要版本，濃縮核心理念、整體架構與關鍵設計，適合高層決策與架構審查。

完整技術細節、實作考量與範例請參閱 **V1.2.1 Full Blueprint**。

---

# Part 1：核心理念

## 1.1 What is Adaptive WAF Closed-Loop Defense?

傳統 WAF 依據既有規則阻擋已知攻擊，但無法應對未知攻擊或攻擊變體。

**Adaptive WAF** 採用「學習型防禦」：

```text
已知攻擊 → 即時阻擋（Stage 1）
未知攻擊 → 行為分析 → 產生新 Policy → 回寫 Edge → 後續直接阻擋（Stage 2）
```

**Closed Loop** 確保防禦效果可驗證：

```text
Deploy Policy → Observe → Feedback → Adjust → 持續優化
```

---

## 1.2 三大核心理念

### ① 雙階段防禦（Two-Stage Defense）

```text
┌─────────────────────────────────────┐
│ Stage 1：Edge Immediate Defense    │
│ - CDN/WAF 既有規則即時阻擋          │
│ - 低延遲、高效率                     │
└─────────────────────────────────────┘
            │ (未命中規則)
            ▼
┌─────────────────────────────────────┐
│ Stage 2：Adaptive Learning         │
│ - 持續分析已放行流量                 │
│ - 發現異常 → 產生新 Policy           │
│ - 回寫 Edge → 後續 Stage 1 直接阻擋  │
└─────────────────────────────────────┘
```

### ② Closed Loop（閉環防禦）

```text
Detect（偵測異常）
    ↓
Analyze（行為分析）
    ↓
Decide（產生 Policy）
    ↓
Deploy（回寫 Edge）
    ↓
Observe（觀察效果）
    ↓
Feedback（回饋驗證）──┐
    │                  │
    └──────────────────┘
```

**閉環成立條件**：
1. ✅ 已放行流量持續分析
2. ✅ 分析結果可轉為 Policy
3. ✅ Policy 可回寫至 Edge
4. ✅ Rule Hit 回流驗證
5. ✅ 後續攻擊在 Edge 阻擋

### ③ Progressive Enforcement（漸進式防禦）

**不採永久封鎖，而是依 Offense Count 漸進延長 TTL**：

| Offense Count | TTL | 說明 |
|---------------|-----|------|
| 0 (首次) | 1 Day | 首次異常 |
| 1 (再犯) | 2 Days | 再次異常 |
| 2 | 3 Days | 第三次 |
| ... | ... | 持續遞增 |
| ≥29 | 30 Days | 上限 |
| Reset | 0 | 30 天無再犯自動歸零 |

**設計目的**：
- 避免永久封鎖
- 降低誤判影響
- 適應 Dynamic IP
- 提供改善機會

---

# Part 2：整體架構

## 2.1 High-Level Architecture

```text
                    Internet
                        │
                        ▼
                 ┌──────────────┐
                 │  CDN / WAF   │ ◄───────┐
                 │  (Stage 1)   │         │
                 └──────┬───────┘         │
                        │                 │
        ┌───────────────┴────────┐        │
        │                        │        │
   已命中規則              未命中規則       │
        │                        │        │
        ▼                        ▼        │
   Edge Block            Application      │
                              │           │
                              ▼           │
                        Log Collector     │
                              │           │
                              ▼           │
                    Kafka Event Platform  │
                              │           │
              ┌───────────────┴───────┐   │
              │                       │   │
              ▼                       ▼   │
      Flink / Risk Engine     Feedback   │
              │                Analysis   │
              ▼                       │   │
      Policy Generator                │   │
              │                       │   │
              ▼                       │   │
      Policy Validator                │   │
              │                       │   │
              ▼                       │   │
        Safety Guard                  │   │
              │                       │   │
              ▼                       │   │
        Policy DB                     │   │
              │                       │   │
              ▼                       │   │
    Policy Orchestrator               │   │
              │                       │   │
              ▼                       │   │
        CDN / WAF API                 │   │
              │                       │   │
              └───────────────────────┴───┘
                   (Policy Sync)
                   (Rule Hit Feedback)
```

---

## 2.2 九大核心元件

| 元件 | 核心職責 |
|------|----------|
| **CDN / WAF** | 執行 Edge 防禦、產生 Log |
| **Log Collector** | 收集並標準化多來源 Log |
| **Kafka Event Platform** | 安全事件匯流排 |
| **Flink / Risk Engine** | 即時行為與風險分析 |
| **Policy Generator** | 產生 Policy Intent（不含 Vendor Rule） |
| **Policy Validator** | 驗證合法性與衝突 |
| **Safety Guard** | 防止誤判與系統自保 |
| **Policy DB** | 管理 Policy 狀態與生命週期 |
| **Policy Orchestrator** | 回寫 CDN / WAF 並管理同步 |

---

# Part 3：關鍵設計亮點

## 3.1 已放行與已阻擋流量都納入分析

```text
Allowed Traffic（通過流量）
    → 行為分析 → 發現異常 → 產生新 Policy

Blocked Traffic（已阻擋流量）
    → 回流分析 → 驗證有效性 → 調整 Policy
```

**傳統 WAF**：Edge Block 即結束

**Adaptive WAF**：Block 後仍持續分析，偵測誤判與攻擊變化

---

## 3.2 Policy Intent vs Vendor Rule（決策與執行分離）

| 層級 | 負責方 | 範例 |
|------|--------|------|
| **Policy Intent** | Policy Generator | "對 ASN 12345 執行 Challenge" |
| **Vendor Rule** | Policy Orchestrator | Cloudflare Firewall Rule JSON |

**優勢**：
- Generator 不需了解 Vendor 語法
- 更換 CDN Vendor 時只需調整 Orchestrator
- Policy 可跨 Vendor 重用

---

## 3.3 Policy Aggregation（避免策略爆炸）

```text
偵測結果：5000 個 IP 發起攻擊

傳統做法：建立 5000 條 IP Block Rule（❌ 超過配額）

Adaptive 做法：
- 分析 5000 IP 分布
- 150 個 Subnet 屬於同一 ASN
- 該 ASN 在正常流量占比 < 0.1%
- 決策：1 條 ASN Challenge Rule（✅ 有效且影響小）
```

---

## 3.4 Safety Guard（保護系統本身）

**問題**：自動化防禦可能造成新的事故

| 風險 | Safety Guard 控制 |
|------|-------------------|
| 誤擋大流量來源 | **Blast Radius Analysis**（評估影響範圍） |
| 短時間建立大量 Rule | **Rule Quota Protection**（控制數量上限） |
| API 呼叫過於頻繁 | **API Quota Protection** + **Policy Batching** |
| Policy 與 Allowlist 衝突 | **Allowlist Enforcement**（保護關鍵來源） |
| 系統異常 | **Circuit Breaker**（暫停自動部署） |

---

## 3.5 API Rate Limit 不是瓶頸

**問題**：大規模攻擊時可能觸發 CDN API Rate Limit

**解決方案**：

| 機制 | 說明 |
|------|------|
| **Policy Batching** | 累積多個 Policy 後批次回寫 |
| **Priority Queue** | 高風險 Policy 優先處理 |
| **Async Queue** | 非緊急 Policy 進入非同步佇列 |
| **Degraded Mode** | API 不可用時改為 Log-only，保留決策但不回寫 |

---

# Part 4：Closed Loop 完整流程

```text
Internet Traffic
      │
      ▼
CDN Existing Policy
      │
      └─ Allowed Traffic
              │
              ▼
      Kafka Event Platform
              │
              ▼
      Behavior Analysis
              │
              ▼
       Risk Evaluation
              │
              ▼
      Policy Generator ◄─────────┐
              │                  │
              ▼                  │
      Policy Aggregation         │
              │                  │
              ▼                  │
      Policy Validator           │
              │                  │
              ▼                  │
        Safety Guard             │
              │                  │
              ▼                  │
         Policy DB               │
              │                  │
              ▼                  │
    Policy Orchestrator          │
              │                  │
              ▼                  │
       CDN / WAF API             │
              │                  │
              ▼                  │
     New Edge Policy             │
              │                  │
              ▼                  │
  Future Requests Blocked        │
              │                  │
              ▼                  │
      Rule Hit Event             │
              │                  │
              ▼                  │
      Feedback Analysis ─────────┘
              │
              ▼
      (Closed Loop 完成)
```

---

# Part 5：Progressive Enforcement Lifecycle

## 5.1 Defense Lifecycle

```text
Attack Event
      │
      ▼
Detection & Risk Evaluation
      │
      ▼
Policy Creation
      │
      ▼
Policy Deployment (CDN/WAF)
      │
      ▼
Policy Enforcement
      │
      ▼
Feedback Collection
      │
      ├─ 攻擊持續 ──► Extension（延長 TTL）
      ├─ 攻擊停止 ──► Early Retirement（提前解除）
      ├─ 疑似誤判 ──► Rollback（回復 + Allowlist）
      └─ TTL 到期 ──► Expiration（自動解除）
```

---

## 5.2 Policy 狀態機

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
    Active ◄────────┐
      │             │
      ├─ TTL Expired ──► Retired
      ├─ Manual Override ──► Suspended
      ├─ Offense Again ──► TTL Extended（N+1）
      └─ False Positive ──► Rollback
```

---

# Part 6：Operational Flow

## 6.1 SOC 日常作業四大循環

```text
Cycle 1: Event Monitoring
    ↓
監控高風險事件、異常流量、系統健康
    ↓
Cycle 2: Policy Review
    ↓
確認新建 Policy、Rule Hit、False Positive
    ↓
Cycle 3: Rule Maintenance
    ↓
維護 Temporary / Expired / Manual / Exception Rule
    ↓
Cycle 4: Feedback Analysis
    ↓
分析攻擊持續性、決定延長 / 解除 / 調整 TTL
    ↓
(回到 Cycle 1)
```

---

## 6.2 SOC 角色轉變

| 傳統 WAF | Adaptive WAF |
|----------|--------------|
| 人工建立規則 | 監控自動化防禦系統 |
| 每個攻擊都需人工介入 | 僅高風險事件需人工審核 |
| 規則建立延遲 | 秒級～分鐘級自動回應 |
| 規則永久存在 | TTL 自動管理，過期自動解除 |

---

# Part 7：核心價值總結

## 7.1 技術價值

1. ✅ **真正的 Closed Loop**：Detect → Deploy → Feedback → Adjust 完整閉環
2. ✅ **雙階段防禦**：Edge 即時 + 後端學習，兼顧效率與覆蓋率
3. ✅ **Progressive Enforcement**：N+1 TTL 避免永久封鎖，降低誤判影響
4. ✅ **Safety Guard 完善**：保護防禦系統本身，避免造成新事故
5. ✅ **決策與執行分離**：Policy Intent vs Vendor Rule，易於維護與擴充
6. ✅ **API Rate Limit 不是瓶頸**：Batching / Priority Queue / Degraded Mode

---

## 7.2 業務價值

| 價值 | 說明 |
|------|------|
| **縮短攻擊窗口** | 從「發現攻擊→人工建規則」(小時級) 縮短為「自動分析→回寫」(分鐘級) |
| **降低誤判風險** | Progressive TTL + Safety Guard + Allowlist Enforcement |
| **減少人工介入** | SOC 從「建立規則」轉為「監控系統」|
| **提升防禦覆蓋率** | 從「已知攻擊」擴展至「未知與變體攻擊」|
| **可驗證的防禦效果** | Rule Hit Feedback 驗證 Policy 是否真正有效 |

---

## 7.3 與傳統 WAF 對比

| 維度 | 傳統 WAF | Adaptive Closed-Loop WAF |
|------|----------|--------------------------|
| **防禦範圍** | 已知攻擊 | 已知 + 未知 + 變體 |
| **回應速度** | 人工建立（小時～天） | 自動回應（分鐘級） |
| **規則管理** | 永久存在或人工刪除 | TTL 自動管理 |
| **誤判處理** | 人工發現與解除 | Blocked Traffic Feedback + False Positive Detection |
| **防禦驗證** | 告警（無法驗證實際效果） | Rule Hit Feedback（可驗證） |
| **系統保護** | 無 | Safety Guard（Blast Radius / Circuit Breaker） |

---

# Part 8：適用場景

## 8.1 適用業務類型

- ✅ Web Application（高流量、面向公網）
- ✅ API Service（需要精細防護）
- ✅ Authentication / Payment（高價值目標）
- ✅ Gaming / E-commerce（Bot 攻擊頻繁）
- ✅ Member Center（Credential Stuffing 風險）

---

## 8.2 適用技術環境

- ✅ CDN / WAF（Cloudflare / AWS WAF / Akamai / Fastly）
- ✅ Hybrid Cloud / Public Cloud / Data Center
- ✅ 具備 Event Platform（Kafka / Kinesis / EventBridge）
- ✅ 具備即時分析能力（Flink / Spark Streaming / 自建）

---

# Part 9：後續步驟

## 9.1 立即可用資源

| 文件 | 用途 |
|------|------|
| **V1.3 Executive Summary**（本文件） | 高層決策與架構審查 |
| **V1.3 Quick Reference** | 流程圖速查與會議簡報 |
| **V1.2.1 Full Blueprint** | 完整技術細節與實作考量 |
| **Technical Review Report** | 技術問題識別與優化建議 |

---

## 9.2 建議閱讀路徑

| 讀者角色 | 建議閱讀 |
|----------|----------|
| **CTO / CISO** | V1.3 Executive Summary（本文件） |
| **Security Architect** | V1.3 Executive Summary → V1.2.1 Full Blueprint（Chapter 6, 7, 9, 10, 11） |
| **Platform Engineering** | V1.3 Quick Reference → V1.2.1 Full Blueprint（Chapter 5, 9.8, 11） |
| **Backend Team** | V1.2.1 Full Blueprint（Chapter 4, 5, 8） |
| **SOC** | V1.3 Executive Summary Part 6 → V1.2.1 Full Blueprint（Chapter 10, 12） |

---

## 9.3 下一步：Detailed Design

本 Blueprint 已完成架構設計，後續可延伸：

1. **Kafka Topic Schema** 設計
2. **Flink SQL** 或 CEP 實作
3. **Policy Database Schema** 設計
4. **CDN Vendor Integration** 規格（Cloudflare / AWS / Akamai）
5. **Deployment Architecture**（Kubernetes / Terraform）
6. **Monitoring & Alerting** 設計
7. **Runbook & SOP**（基於 Chapter 12 Operational Flow）

---

# 結論

**Adaptive WAF Closed-Loop Defense** 透過雙階段防禦、閉環驗證與漸進式執法，實現：

1. ✅ 從「被動防禦」到「主動學習」
2. ✅ 從「已知攻擊」到「未知攻擊」
3. ✅ 從「人工建規則」到「自動化閉環」
4. ✅ 從「無法驗證」到「可驗證效果」

本架構可作為企業級 WAF 演進的參考藍圖。

---

**完整技術細節請參閱：V1.2.1 Full Blueprint (2,750 lines)**

---

*End of V1.3 Executive Summary*
