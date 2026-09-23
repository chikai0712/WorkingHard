# HexSec Team 工具研究計劃

## 研究目標
- 身份：滲透測試人員
- 目的：改進防禦措施
- 範圍：HexSec Team 公開工具分析

## 研究優先級

### Phase 1: 基礎偵察工具（低風險）
1. **admin-panel-finder** ⭐ 69 stars
   - 用途：發現管理面板
   - 風險等級：低
   - 防禦價值：了解攻擊者如何發現管理介面

### Phase 2: AI 輔助工具（中風險）
2. **worm-gpt** ⭐ 337 stars
   - 用途：LLM CLI 介面
   - 風險等級：中
   - 防禦價值：理解 AI 如何被用於安全測試

3. **HexSecGPT** ⭐ 351 stars
   - 用途：無限制 AI 對話
   - 風險等級：中
   - 防禦價值：了解 AI 繞過安全限制的方法

### Phase 3: 進階攻擊工具（高風險 - 需隔離環境）
4. **Clematis_GUI** ⭐ 65 stars
   - 用途：Shellcode 轉換與記憶體執行
   - 風險等級：高
   - 防禦價值：理解無檔案攻擊技術

5. **go-invoker-clr** ⭐ 32 stars
   - 用途：CLR Host + AMSI 繞過
   - 風險等級：高
   - 防禦價值：改進 AMSI 和 EDR 檢測

6. **CVE-2025-8088-Winrar-Tool** ⭐ 43 stars
   - 用途：WinRAR 路徑遍歷漏洞利用
   - 風險等級：高
   - 防禦價值：了解最新漏洞利用技術

## 安全研究環境需求

### 虛擬機配置
```
Host: macOS (當前系統)
VM1: Windows 10/11 (攻擊工具測試)
  - 無網路連線
  - 快照功能啟用
  - Process Monitor 安裝
  - Sysmon 配置

VM2: Linux (Kali/Ubuntu)
  - 用於分析 Python/Go 工具
  - 靜態分析工具
```

### 監控工具
- Process Monitor (Windows)
- Sysmon (Windows)
- Wireshark (網路流量)
- IDA Free / Ghidra (逆向工程)

## 研究方法論

### 對於每個工具
1. **靜態分析**
   - 閱讀 README 和文件
   - 檢查原始碼結構
   - 識別關鍵函數和 API 呼叫
   - 檢查是否有可疑行為

2. **動態分析**
   - 在隔離環境執行
   - 監控系統呼叫
   - 記錄網路活動
   - 分析檔案系統變更

3. **防禦建議**
   - 記錄 IOC (Indicators of Compromise)
   - YARA 規則編寫
   - EDR 檢測規則
   - SIEM 告警規則

## 輸出成果

### 每個工具的分析報告應包含
- [ ] 工具功能概述
- [ ] 技術實作細節
- [ ] 攻擊流程分析
- [ ] IOC 清單
- [ ] 檢測規則（YARA/Sigma）
- [ ] 防禦建議
- [ ] 緩解措施

## 法律與道德聲明

✅ 本研究僅用於：
- 改進防禦能力
- 開發檢測規則
- 教育和培訓
- 合法授權的測試環境

❌ 絕不用於：
- 未授權的系統攻擊
- 惡意目的
- 違反法律的行為

---

研究日期：2026-07-25
研究者：CK Chiu
