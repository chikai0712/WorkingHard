# Adaptive WAF Closed-Loop Defense Blueprint
# V1.3 Quick Reference

| 欄位 | 內容 |
|------|------|
| **Document Type** | Quick Reference - Flow Diagrams & Lookup Tables |
| **Version** | V1.3 |
| **Purpose** | 流程圖速查、會議簡報、快速對齊 |
| **Reading Time** | 15 minutes |

---

## 使用說明

本文件提供 Adaptive WAF 核心流程圖與速查表，適合：
- 會議簡報
- 跨團隊快速對齊  
- 流程圖查閱
- 元件職責速查

完整說明請參閱：
- **V1.3 Executive Summary**（高層摘要）
- **V1.2.1 Full Blueprint**（完整技術文件）

---

# 核心流程圖集

請參閱獨立文件或使用 V1.3 Executive Summary 中的完整流程圖。

核心流程包括：
1. 雙階段防禦流程
2. Closed Loop 完整流程
3. Policy Decision Chain
4. Progressive TTL Lifecycle
5. Defense Lifecycle State Machine
6. SOC Operational Flow

---

# 快速查找表

## 九大核心元件職責

| 元件 | 主要職責 | 不負責 |
|------|----------|--------|
| **CDN / WAF** | 執行 Edge 防禦、產生 Log | 行為分析 |
| **Log Collector** | 收集並標準化 Log | 風險判斷 |
| **Kafka** | 事件匯流排 | 防禦邏輯 |
| **Flink / Risk Engine** | 行為與風險分析 | 回寫 CDN |
| **Policy Generator** | 產生 Policy Intent | 產生 Vendor Rule |
| **Policy Validator** | 驗證合法性與衝突 | API 配額評估 |
| **Safety Guard** | 防止誤判與自保 | 風險分析 |
| **Policy DB** | 管理狀態與生命週期 | 直接下發變更 |
| **Policy Orchestrator** | 回寫 CDN / WAF | 產生 Policy |

---

## 攻擊類型對應策略

| Attack Type | Recommended Policy |
|-------------|-------------------|
| Layer 7 DDoS | Rate Limit |
| Login Abuse | Challenge |
| Bot Traffic | Managed Challenge |
| API Abuse | Temporary Block |
| Credential Stuffing | Temporary Block |

---

## Progressive TTL 對照表

| Offense Count | TTL |
|---------------|-----|
| 0 (首次) | 1 Day |
| 1 (再犯) | 2 Days |
| 2 | 3 Days |
| ... | ... |
| ≥29 | 30 Days (上限) |
| Reset | 30 天無再犯 |

---

## Safety Guard 控制機制

| 控制項 | 目的 |
|--------|------|
| Allowlist Enforcement | 保護關鍵來源 |
| Blast Radius Analysis | 評估影響範圍 |
| API Quota Protection | 避免 API 超限 |
| Rule Quota Protection | 控制 Rule 數量 |
| Circuit Breaker | 異常時暫停 |
| Rollback Capability | 快速回復 |

---

## 術語速查

| 術語 | 說明 |
|------|------|
| Policy Intent | 防禦策略意圖 |
| Vendor Rule | CDN/WAF 實際規則 |
| Progressive TTL | 依 Offense Count 遞增 |
| Blast Radius | Policy 影響範圍 |
| Closed Loop | 偵測→決策→回寫→回饋 |

---

**詳細流程圖與完整說明請參閱：**
- V1.3 Executive Summary
- V1.2.1 Full Blueprint

---

*End of V1.3 Quick Reference*
