# Technical Deep Review - Architecture & Strategy Issues

| 項目 | 內容 |
|------|------|
| **Review Type** | Technical Deep Dive - Architecture / Framework / Strategy |
| **Focus** | 技術可行性、架構盲點、策略風險、實作挑戰 |
| **Date** | 2026-08-01 |

---

## Executive Summary

經深度技術審查，發現 **7 個需要優化的技術問題** 與 **3 個架構盲點**。

這些問題不影響 Blueprint 整體邏輯，但需要在 Detailed Design 階段補充或調整。

---

## Critical Issues（關鍵問題）

### ❌ Issue 1: CDN API Rate Limit 可能成為瓶頸

**問題描述**

當前架構假設 Policy Orchestrator 可即時透過 CDN API 回寫規則，但實際上：

- Cloudflare API Rate Limit：1200 req/5min（免費版更低）
- AWS WAF API：5 TPS（Transactions Per Second）
- Akamai Fast Purge：50,000 objects/second（但 Rule Update 更慢）

在大規模 DDoS 或 Bot 攻擊時，短時間內可能產生數百條 Policy，會直接觸發 API Rate Limit。

**當前設計缺失**

- Chapter 11.6 提到 API Quota Protection，但未說明當 API Limit 觸發時的 Fallback 機制
- 缺少 Policy Batching（批次回寫）策略
- 缺少 Priority Queue（優先級排程）機制

**建議修正**

在 Chapter 9.8 Policy Orchestrator 補充：

```markdown
### 9.8.3 API Rate Limit Handling

當 CDN API Rate Limit 即將觸發時，Orchestrator 採用以下機制：

| 機制 | 說明 |
|------|------|
| Policy Batching | 累積多個 Policy 後批次回寫（例如每 10 秒一批） |
| Priority Queue | 高風險 Policy 優先回寫（例如正在攻擊的 IP 優先於歷史累犯） |
| Async Queue | 非緊急 Policy 進入非同步佇列，避免阻塞關鍵路徑 |
| Degraded Mode | API 完全不可用時，改為 Log-only Mode，保留決策但不回寫 |
```

**優先級**：🔴 High（必須在 Detailed Design 補充）

---

### ❌ Issue 2: Progressive TTL 可能被攻擊者利用

**問題描述**

當前 Progressive TTL 設計：

- 首次 1 天、再犯 2 天、3 天...
- 30 天無再犯則 Reset

攻擊者可以利用此機制：

1. 發起攻擊，被封鎖 1 天
2. 等待 1 天後攻擊自動解除
3. 等待 31 天（超過 30 天 Reset 門檻）
4. 重新攻擊，又回到 1 天封鎖

**當前設計缺失**

- 缺少「累積攻擊強度」的概念
- 缺少「再犯時間窗口」的考量
- 缺少「永久封鎖」的例外機制

**建議修正**

在 Chapter 10.4 Offense Count Reset 補充：

```markdown
### 10.4.2 Reset 條件調整

Reset 條件不應單純依賴「30 天無再犯」，而應考慮：

| 條件 | 說明 |
|------|------|
| 輕微異常 | 30 天無再犯自動 Reset |
| 中度異常 | 60 天無再犯 + Rule Hit < 100 次 |
| 嚴重異常 | 90 天無再犯 + 人工審核 |
| 惡意確認 | 不自動 Reset，需 SOC 明確解除 |

嚴重異常定義：
- 單次攻擊流量 > 10,000 requests
- 觸發多種攻擊特徵（例如 DDoS + Credential Stuffing）
- 已被 Threat Intelligence 標記為惡意
```

**優先級**：🟡 Medium（建議在 V1.3 補充）

---

### ❌ Issue 3: Policy Aggregation 缺少 Cost-Benefit 分析

**問題描述**

Chapter 9.4 Policy Aggregation 提到：

> 5000 個 IP → Subnet → ASN → Fingerprint

但缺少「如何選擇最佳 Aggregation Level」的量化標準。

例如：
- IP Block：精準度高，但 Rule 數量爆炸
- ASN Block：Rule 數量少，但誤判風險高

**當前設計缺失**

- 缺少 Cost Function（成本函數）
- 缺少 False Positive Rate 預估
- 缺少 Rule Efficiency Metric（規則效率指標）

**建議修正**

在 Chapter 9.4 補充：

```markdown
### 9.4.3 Aggregation Level Selection

選擇 Aggregation Level 時，需評估以下指標：

| 指標 | 計算方式 |
|------|----------|
| Rule Efficiency | (被阻擋的攻擊流量) / (總影響流量) |
| False Positive Rate | (誤判流量) / (總影響流量) |
| Rule Cost | 1 條 Rule 的 API / 配額成本 |

選擇邏輯：
1. 計算每個 Aggregation Level 的 Rule Efficiency
2. 若 Efficiency > 90% 且 False Positive Rate < 1%，選擇該 Level
3. 若無法同時滿足，優先選擇 False Positive Rate 較低者
4. 若 Rule Cost 即將超過配額，強制選擇更高 Aggregation Level

範例：
- 5000 IP 分散於 200 Subnet，其中 150 Subnet 屬於同一 ASN
- ASN 在正常流量中占比 0.1%
- 預估 False Positive Rate < 1%
- → 選擇 ASN Level（1 條 Rule 取代 5000 條）
```

**優先級**：🟡 Medium（建議在 V1.3 補充）

---

### ❌ Issue 4: 缺少「已命中規則的流量」的處理

**問題描述**

當前架構中，CDN Block 的流量似乎只產生 Security Event，但未進入分析流程。

實際上，**已阻擋流量也應該被分析**，因為：

- 可能是 False Positive（誤判）
- 可能需要調整 Rule 參數
- 可能需要升級防禦層級（例如 Challenge → Block）

**當前設計缺失**

- Chapter 2.2.1 只說明「Edge Block」產生 Security Event
- 但 Chapter 5、6、7 的 Event Flow 都只討論「已放行流量」
- 缺少「已阻擋流量的 Feedback Loop」

**建議修正**

在 Chapter 7.3 Feedback Mechanism 補充：

```markdown
### 7.3.2 Blocked Traffic Feedback

已阻擋流量同樣需要進入 Feedback Loop：

| Feedback 類型 | 用途 |
|---------------|------|
| Block Count Trend | 觀察封鎖數量是否持續增加（攻擊仍在持續） |
| Challenge-to-Block Ratio | 若 Challenge Pass Rate < 10%，考慮升級為 Block |
| False Positive Signal | 若正常使用者回報無法存取，檢查是否誤判 |
| Attack Pattern Evolution | 分析已阻擋流量的特徵變化，偵測攻擊變體 |

Blocked Traffic 不應「到此結束」，而應：
1. 回流 Kafka Event Platform
2. 供 Risk Engine 持續分析
3. 驗證 Policy 是否需要調整（延長 TTL / 升級防禦等級 / 加入 Allowlist）
```

**優先級**：🟡 Medium（建議在 V1.3 補充）

---

### ⚠️ Issue 5: Safety Guard 的 Blast Radius 門檻過於靜態

**問題描述**

Chapter 11.5 Blast Radius Analysis 提到：

> 若超過預設門檻（例如 5%），則拒絕部署

但實際上，5% 門檻是否合理取決於業務特性：

- Gaming 業務：單一 ASN 可能占 20%（例如某國家電信商）
- E-commerce：流量分散，單一 ASN > 5% 已屬異常
- API Service：可能只有少數合作夥伴，單一 ASN > 30% 正常

**當前設計缺失**

- Blast Radius 門檻應該是「動態」的，而非固定 5%
- 缺少「歷史基線」的概念
- 缺少「業務感知」的 Blast Radius 評估

**建議修正**

在 Chapter 11.5 補充：

```markdown
### 11.5.2 Dynamic Blast Radius Threshold

Blast Radius 門檻應依據歷史基線動態調整：

| 基線類型 | 門檻計算方式 |
|----------|--------------|
| 歷史平均 | 過去 30 天該 Target 的平均流量占比 |
| 業務上限 | 該 Target 在正常情況下的最大流量占比 |
| 異常倍數 | 若當前流量 > 歷史平均 × 3 倍，視為異常 |

範例：
- 某 ASN 過去 30 天平均占比 15%
- 業務上限設定為 20%（已知正常）
- Blast Radius 門檻設為 20%
- 當前占比 18% → 通過
- 當前占比 25% → 拒絕

特殊情境：
- 新服務尚無歷史基線 → 採用保守預設值（例如 5%）
- 流量分布極度不均 → 人工設定 Allowlist
```

**優先級**：🟡 Medium（建議在 V1.3 補充）

---

### ⚠️ Issue 6: 缺少「Policy 衝突解決」機制

**問題描述**

當前架構中，Policy Validator 檢查「是否與既有規則衝突」，但未說明如何解決衝突。

例如：
- Policy A：Allow IP 1.2.3.4
- Policy B：Block Subnet 1.2.3.0/24
- 兩者衝突，應該以哪個為準？

**當前設計缺失**

- Chapter 9.5 只提到「Conflict Check」，但未定義衝突解決邏輯
- 缺少 Policy Priority（優先級）機制
- 缺少 Policy Override（覆寫）規則

**建議修正**

在 Chapter 9.5 補充：

```markdown
### 9.5.2 Conflict Resolution

當 Policy 衝突時，採用以下優先級：

| 優先級 | Policy 類型 | 說明 |
|--------|-------------|------|
| 1 | Manual Allowlist | 人工白名單優先級最高 |
| 2 | System Allowlist | 系統關鍵來源（Payment Gateway 等） |
| 3 | Specific Rule | 更精確的 Rule 優先（IP > Subnet > ASN） |
| 4 | Auto-generated Block | 系統自動產生的封鎖 |
| 5 | Challenge | Challenge 優先級最低 |

範例：
- Manual Allowlist IP 1.2.3.4 vs Auto Block Subnet 1.2.3.0/24
- → Allowlist 優先，該 IP 不受 Subnet Block 影響

衝突處理流程：
1. Validator 檢測到衝突
2. 依優先級判斷是否允許部署
3. 若優先級相同，拒絕部署並告警
4. 需 SOC 人工解決衝突
```

**優先級**：🟡 Medium（建議在 V1.3 補充）

---

### ⚠️ Issue 7: Feedback Loop 的延遲問題

**問題描述**

當前架構假設 Feedback Loop 是「即時」的，但實際上：

- CDN Log 延遲：1～5 分鐘
- Kafka → Flink：秒級
- Policy 回寫：30 秒～數分鐘
- CDN Edge 同步：全球同步可能需 30 秒～2 分鐘

總延遲可能達到 **5～10 分鐘**。

在此期間，攻擊可能已經造成影響。

**當前設計缺失**

- 缺少「Feedback Loop 延遲」的討論
- 缺少「緊急防禦」與「常規防禦」的分級
- 缺少「Edge 端初步防禦」機制

**建議修正**

在 Chapter 7.2 Closed-Loop Flow 補充：

```markdown
### 7.2.2 Feedback Loop Latency

Closed Loop 不是零延遲，實際延遲包括：

| 階段 | 延遲 |
|------|------|
| CDN Log 產生 | 1～5 分鐘 |
| Log Collector → Kafka | 10～30 秒 |
| Flink Analysis | 秒級～分鐘級 |
| Policy Decision | 秒級 |
| CDN API 回寫 | 30 秒～數分鐘 |
| 全球 Edge 同步 | 30 秒～2 分鐘 |
| **總延遲** | **5～10 分鐘** |

緩解策略：

| 策略 | 說明 |
|------|------|
| Edge-side Rate Limiting | CDN 端預設 Rate Limit，即使 Policy 未生效也有基本防護 |
| Emergency Fast Path | 高風險事件走快速通道（例如繞過 Validator 直接部署） |
| Progressive Defense | 先部署 Challenge（延遲較低），再升級為 Block |
| Pre-deployment | 預先部署常見攻擊 Pattern（例如已知 Bot UA） |
```

**優先級**：🟡 Medium（建議在 V1.3 補充）

---

## Architecture Blind Spots（架構盲點）

### 🔵 Blind Spot 1: 缺少「Multi-Tenant」架構考量

**問題描述**

當前架構假設「單一租戶」，但實際上：

- CDN 可能服務多個業務線（例如 Web / API / Mobile）
- Policy DB 需要支援多租戶隔離
- Blast Radius 需要「per-tenant」計算

**影響**

若未來需要支援 Multi-Tenant，當前架構需要大幅調整。

**建議**

在 V2.0 擴充 Multi-Tenant 架構設計。

**優先級**：🔵 Low（V2.0 考慮）

---

### 🔵 Blind Spot 2: 缺少「Cost Model」

**問題描述**

當前架構未討論成本：

- CDN API 呼叫成本
- Kafka / Flink 運算成本
- Rule 數量對 CDN 帳單的影響

**影響**

實務上，CDN Rule 數量可能影響帳單（例如 Cloudflare 依 Rule 數量計費）。

**建議**

在 V2.0 加入 Cost Model 與 ROI 分析。

**優先級**：🔵 Low（V2.0 考慮）

---

### 🔵 Blind Spot 3: 缺少「Machine Learning」擴充路徑

**問題描述**

當前架構依賴「規則型分析」（Behavior Analysis / Risk Evaluation），但未預留 ML 擴充空間。

**影響**

若未來需要引入 ML（例如 Anomaly Detection / UEBA），需要重新設計 Detection Layer。

**建議**

在 V2.0 擴充 ML / UEBA 章節。

**優先級**：🔵 Low（V2.0 考慮）

---

## Optimization Recommendations（優化建議）

### 立即修正（V1.2 → V1.2.1）

1. ✅ **補充 Chapter 9.8.3**：API Rate Limit Handling
2. ✅ **補充 Chapter 7.3.2**：Blocked Traffic Feedback

### 建議擴充（V1.3）

3. ⚠️ **調整 Chapter 10.4**：Progressive TTL Reset 條件分級
4. ⚠️ **補充 Chapter 9.4.3**：Aggregation Cost-Benefit 分析
5. ⚠️ **補充 Chapter 11.5.2**：Dynamic Blast Radius Threshold
6. ⚠️ **補充 Chapter 9.5.2**：Policy Conflict Resolution
7. ⚠️ **補充 Chapter 7.2.2**：Feedback Loop Latency

### 未來版本（V2.0）

8. 🔵 Multi-Tenant 架構設計
9. 🔵 Cost Model 與 ROI 分析
10. 🔵 Machine Learning / UEBA 擴充

---

## Conclusion

**總結**：當前架構邏輯完整，但在「實作細節」與「邊界情境」上有 7 個需要補充的技術問題。

建議：
- **V1.2.1**：補充 Issue 1 & 4（API Rate Limit / Blocked Traffic Feedback）
- **V1.3**：補充 Issue 2, 3, 5, 6, 7（Progressive TTL / Aggregation / Blast Radius / Conflict / Latency）
- **V2.0**：擴充 Multi-Tenant / Cost Model / ML

這些補充不影響當前 Blueprint 發布，但建議在 Detailed Design 階段納入。

---

*End of Technical Deep Review*
