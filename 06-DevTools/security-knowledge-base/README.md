# Security Knowledge Base

> 資安維運知識中心 | 漏洞研究 | 防禦策略 | 工具使用指南

**🗺️ [快速導覽索引](./導覽索引.md)** - 所有文件的快速跳轉表格

---

## 📁 目錄結構

```
security-knowledge-base/
├── README.md                      ← 你在這裡
├── 資安維運與漏洞總筆記.md          ← 主筆記（資安工具 + SQL 注入完整指南）
├── frameworks/                    ← 資安框架與標準 ⭐ 新增
│   └── OWASP/
│       ├── OWASP-Top-10-2025-深度剖析.md
│       └── 威脅與漏洞對照表.md
├── vulnerabilities/               ← 各類漏洞深度研究
│   ├── SQL注入完整指南.md
│   ├── XSS-跨站腳本攻擊實戰指南.md
│   ├── CSRF-跨站請求偽造實戰指南.md
│   ├── SSRF-服務端請求偽造完整指南.md
│   ├── IDOR-不安全直接物件參照完整指南.md
│   ├── XXE-外部實體注入完整指南.md
│   ├── 支付邏輯漏洞完整指南.md
│   └── 配置安全不當與XXE完整指南.md
├── tools/                         ← 工具使用手冊與最佳實踐
│   ├── Burp-Suite-實戰使用手冊.md
│   └── 資安檢測工具完整對照表.md
├── defense/                       ← 防禦策略與加固指南
│   ├── 藍隊防禦總覽.md
│   ├── SIEM規則模板庫.md
│   └── 藍隊實戰演練手冊.md
└── case-studies/                  ← 真實案例分析
    └── 真實漏洞案例分析.md
```

---

## 📖 核心文件

### 主要學習資料

1. **[資安維運與漏洞總筆記](./資安維運與漏洞總筆記.md)**  
   工具清單（30+ 工具）+ SQL 注入完整指南

2. **[OWASP Top 10 2025 深度剖析](./frameworks/OWASP/OWASP-Top-10-2025-深度剖析.md)** ⭐ 新增  
   2025 最新威脅框架完整解析（A01-A10）+ SDLC 縱深防禦矩陣

3. **[威脅與漏洞對照表](./frameworks/OWASP/威脅與漏洞對照表.md)** ⭐ 新增  
   OWASP Top 10 與本知識庫漏洞指南快速對照表

### 漏洞研究指南（9個）

- [SQL 注入完整指南](./vulnerabilities/SQL注入完整指南.md)
- [XSS 跨站腳本攻擊實戰指南](./vulnerabilities/XSS-跨站腳本攻擊實戰指南.md)
- [CSRF 跨站請求偽造實戰指南](./vulnerabilities/CSRF-跨站請求偽造實戰指南.md)
- [SSRF 服務端請求偽造完整指南](./vulnerabilities/SSRF-服務端請求偽造完整指南.md)
- [IDOR 不安全直接物件參照完整指南](./vulnerabilities/IDOR-不安全直接物件參照完整指南.md)
- [XXE 外部實體注入完整指南](./vulnerabilities/XXE-外部實體注入完整指南.md)
- [支付邏輯漏洞完整指南](./vulnerabilities/支付邏輯漏洞完整指南.md)
- [配置安全不當與XXE完整指南](./vulnerabilities/配置安全不當與XXE完整指南.md)
- [配置安全不當實戰案例集](./vulnerabilities/配置安全不當-實戰案例集.md)

### 防禦與工具

- [WAF 防禦能力分析 - 對抗 OWASP Top 10](./defense/WAF防禦能力分析.md) ⭐ 新增
- [藍隊防禦總覽](./defense/藍隊防禦總覽.md) - SQL/XSS/CSRF 防禦與偵測
- [SIEM 規則模板庫](./defense/SIEM規則模板庫.md) - 15+ Splunk/ELK 即用規則
- [藍隊實戰演練手冊](./defense/藍隊實戰演練手冊.md) - 事件回應 SOP
- [Nuclei vs Burp Suite 工具對比指南](./tools/Nuclei-vs-Burp-Suite-工具對比指南.md) ⭐ 新增
- [Burp Suite 實戰使用手冊](./tools/Burp-Suite-實戰使用手冊.md)
- [資安檢測工具完整對照表](./tools/資安檢測工具完整對照表.md)
- [AI 自主攻防架構 - HexStrike MCP 完整指南](./tools/AI自主攻防架構-HexStrike-MCP完整指南.md) ⭐ 新增

---

## 📖 核心文件（舊版）

### [資安維運與漏洞總筆記](./資安維運與漏洞總筆記.md)

**內容概要：**

1. **資安檢測與維運工具 Master Checklist**
   - 資產偵查與域名/源站探測（14+ 工具）
   - 連接埠與服務探測（3 工具）
   - 自動化漏洞與組態掃描（6 工具）
   - 網頁攔截與分析（Burp Suite）
   - 漏洞利用與 Webshell 管理（3+ 工具）
   - 數據處理與輔助工具

2. **SQL 注入 (SQLi) 全方位指南**
   - 核心鐵則與三種攻擊數據來源
   - 四大分類體系（資料型態、生命週期、技術響應）
   - 經典 Payload 拆解分析
   - 根本防禦：預編譯與參數化查詢（含 PHP 實作範例）

---

## 🎯 使用指南

### 初學者路徑

1. 先讀 [資安維運與漏洞總筆記](./資安維運與漏洞總筆記.md) 的「工具 Master Checklist」部分
2. 理解工具分類與各自角色定位
3. 深入學習 SQL 注入章節，理解參數化查詢原理
4. 參考 [PentAGI 專案](../pentagi/) 進行實作練習

### 進階使用者路徑

1. 依專題分類查閱對應的深度研究文件（`vulnerabilities/` 目錄）
2. 參考工具使用手冊（`tools/` 目錄）進行實戰演練
3. 閱讀真實案例分析（`case-studies/` 目錄）學習實戰經驗
4. 應用防禦策略（`defense/` 目錄）加固自己的系統

---

## 🔗 相關專案連結

| 專案 | 路徑 | 說明 |
|------|------|------|
| **PentAGI** | `../pentagi/` | AI 驅動的自動化滲透測試平台 |
| **HexSecTeam** | `../hexsecteam/` | 資安團隊工具集 |
| **Load Testing** | `../load-testing/` | 壓力測試工具 |
| **HAR Tools** | `../har-tools/` | HTTP Archive 分析工具 |
| **Automation** | `../automation/` | 自動化腳本集合 |

---

## 🔄 同步到 Notion

### 方法 1：手動匯入（最簡單）

1. 開啟 Notion
2. 點擊右上角 `...` → `Import` → `Markdown`
3. 選擇 `.md` 檔案
4. 完成！

### 方法 2：使用自動化腳本

```bash
# 1. 安裝依賴
pip install -r scripts/requirements.txt

# 2. 設定 Notion API Token
export NOTION_TOKEN="your_token_here"
export NOTION_PARENT_PAGE_ID="your_page_id_here"

# 3. 執行同步
python scripts/sync-to-notion.py
```

📖 **詳細設定指南**: [NOTION_SYNC_GUIDE.md](scripts/NOTION_SYNC_GUIDE.md)

---

## 📝 貢獻指南

### 新增漏洞研究文件

1. 在 `vulnerabilities/` 下建立對應類別目錄
2. 使用統一格式：
   - 漏洞原理說明
   - 攻擊向量分析
   - 實際 Payload 範例
   - 防禦方法與最佳實踐
   - 參考資源連結

### 新增工具使用手冊

1. 在 `tools/` 下建立對應工具目錄
2. 包含內容：
   - 工具簡介與應用場景
   - 安裝與配置
   - 基本使用範例
   - 進階技巧
   - 常見問題排解

### 新增案例分析

1. 在 `case-studies/` 下建立案例文件
2. 包含內容：
   - 背景與目標
   - 偵察與資訊蒐集過程
   - 漏洞發現與利用
   - 防禦建議
   - 經驗教訓

---

## 🔄 更新記錄

| 日期 | 更新內容 |
|------|----------|
| 2026-07-26 | 初始化知識庫，建立主筆記與目錄結構規劃 |

---

## 📚 外部資源

### 官方文件

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [OWASP Web Security Testing Guide](https://owasp.org/www-project-web-security-testing-guide/)
- [CWE (Common Weakness Enumeration)](https://cwe.mitre.org/)
- [CVE (Common Vulnerabilities and Exposures)](https://cve.mitre.org/)

### 學習資源

- [PortSwigger Web Security Academy](https://portswigger.net/web-security)
- [HackTricks](https://book.hacktricks.xyz/)
- [PayloadsAllTheThings](https://github.com/swisskyrepo/PayloadsAllTheThings)

### 工具官網

- [Burp Suite](https://portswigger.net/burp)
- [Metasploit](https://www.metasploit.com/)
- [Nmap](https://nmap.org/)
- [sqlmap](https://sqlmap.org/)

---

**維護者**: CK Chiu  
**建立日期**: 2026-07-26  
**授權**: 僅供內部學習與研究使用
