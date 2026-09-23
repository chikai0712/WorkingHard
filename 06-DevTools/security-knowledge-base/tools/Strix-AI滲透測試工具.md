# Strix - AI 滲透測試工具完整指南

> **最後更新**: 2026-07-30  
> **工具類型**: AI 自主滲透測試代理  
> **授權**: 開源 (Open Source)  
> **官方網站**: https://www.strix.ai/  
> **GitHub**: https://github.com/usestrix/strix

**[📑 返回主筆記](../資安維運與漏洞總筆記.md)**

---

## 📖 目錄

- [工具簡介](#工具簡介)
- [核心特性](#核心特性)
- [安裝與設定](#安裝與設定)
- [使用方式](#使用方式)
- [實戰場景](#實戰場景)
- [與其他工具比較](#與其他工具比較)
- [最佳實踐](#最佳實踐)
- [參考資源](#參考資源)

---

## 🎯 工具簡介

**Strix** 是一個開源的 **AI 驅動滲透測試工具**，專為 AI 時代的自主安全測試而設計。

### 核心定位

- **自主 AI 代理**: 利用大型語言模型（LLM）自動化執行滲透測試任務
- **智能決策**: AI 能根據掃描結果自主決定下一步測試策略
- **工具整合**: 整合多種安全工具，形成完整的自動化測試流程
- **開源透明**: 完全開源，可自定義和擴展

### 使用場景

✅ 自動化滲透測試  
✅ 安全研究與漏洞發現  
✅ 紅隊演練輔助工具  
✅ 安全培訓與學習  
✅ 持續安全驗證（CI/CD 整合）

---

## ⚡ 核心特性

### 1. AI 驅動的自主測試

```
傳統工具: 人工 → 設定掃描參數 → 執行 → 人工分析結果 → 人工決定下一步
Strix:    人工 → 設定目標 → AI 自主完成整個測試流程
```

**優勢:**
- 減少人工介入時間
- AI 可以快速適應不同的目標環境
- 自動關聯多個漏洞發現完整攻擊鏈

### 2. 多工具整合

Strix 可以自動調用多種安全工具：
- **Nmap** - 端口掃描與服務識別
- **Nuclei** - 漏洞模板掃描
- **sqlmap** - SQL 注入測試
- **Burp Suite** - Web 應用測試
- **Metasploit** - 漏洞利用

### 3. 智能報告生成

- 自動整理測試結果
- 生成結構化報告
- 提供修復建議
- 風險評分與優先級排序

### 4. 可擴展架構

- 支援自定義測試模組
- 可整合新的安全工具
- 插件式架構設計

---

## 🚀 安裝與設定

### 系統要求

- **作業系統**: Linux / macOS / Windows (WSL2)
- **Python**: 3.8+
- **記憶體**: 至少 4GB RAM
- **網路**: 需要連接到 LLM API（或本地 LLM）

### 安裝步驟

#### 方法 1: 從 GitHub 安裝

```bash
# 克隆倉庫
git clone https://github.com/usestrix/strix.git
cd strix

# 安裝依賴
pip install -r requirements.txt

# 安裝 Strix
pip install -e .
```

#### 方法 2: 使用 pip 安裝（如果已發布）

```bash
pip install strix-pentest
```

### 基礎設定

1. **配置 LLM API**

```bash
# 編輯配置檔案
nano ~/.strix/config.yaml
```

```yaml
# 配置範例
llm:
  provider: "openai"  # 或 "anthropic", "ollama"
  api_key: "your-api-key-here"
  model: "gpt-4"
  
tools:
  nmap_path: "/usr/bin/nmap"
  nuclei_path: "/usr/local/bin/nuclei"
  sqlmap_path: "/usr/bin/sqlmap"
  
output:
  report_format: "html"  # html, json, markdown
  log_level: "info"
```

2. **驗證安裝**

```bash
strix --version
strix --check-dependencies
```

---

## 📋 使用方式

### 基本指令

#### 1. 快速掃描

```bash
# 對單一目標進行基礎掃描
strix scan --target example.com

# 指定掃描深度
strix scan --target example.com --depth medium
```

#### 2. 完整滲透測試

```bash
# 自主滲透測試模式
strix pentest --target https://example.com \
              --scope "*.example.com" \
              --output report.html
```

#### 3. 指定測試類型

```bash
# 只進行 Web 應用測試
strix scan --target https://example.com --type web

# 只進行網路層測試
strix scan --target 192.168.1.0/24 --type network

# 組合測試
strix scan --target example.com --type web,api,network
```

### 進階功能

#### 4. 互動模式

```bash
# 啟動互動式 AI 助手
strix interactive

# 在互動模式中，你可以：
# - 與 AI 對話討論測試策略
# - 請求 AI 執行特定測試
# - 查詢測試結果並要求深入分析
```

#### 5. 自動化工作流

```bash
# 使用預定義的測試工作流
strix workflow --target example.com --template owasp-top10

# 自定義工作流
strix workflow --target example.com --config custom-workflow.yaml
```

#### 6. 持續監控模式

```bash
# 定期掃描並報告變化
strix monitor --target example.com --interval 24h --alert email
```

---

## 🎯 實戰場景

### 場景 1: Web 應用安全評估

```bash
# 完整的 Web 應用測試
strix pentest --target https://testsite.com \
              --type web \
              --checks sqli,xss,csrf,ssrf,lfi,rce \
              --depth deep \
              --output web-pentest-report.html

# AI 會自動：
# 1. 爬取網站結構
# 2. 識別輸入點（表單、參數、API）
# 3. 測試常見漏洞
# 4. 嘗試繞過 WAF
# 5. 關聯多個漏洞形成攻擊鏈
# 6. 生成詳細報告
```

### 場景 2: API 安全測試

```bash
# 基於 OpenAPI/Swagger 規範測試
strix api-test --spec https://api.example.com/swagger.json \
               --auth-token "Bearer xxx" \
               --test-data testdata.json

# AI 會自動：
# 1. 解析 API 規範
# 2. 測試認證與授權
# 3. 檢測 BOLA/BFLA
# 4. 測試輸入驗證
# 5. 檢查敏感數據洩露
```

### 場景 3: 內網滲透測試

```bash
# 已獲得內網立足點後的橫向移動
strix lateral --target 192.168.1.0/24 \
              --initial-access 192.168.1.50 \
              --credentials creds.txt \
              --objective "find domain admin"

# AI 會自動：
# 1. 掃描內網資產
# 2. 嘗試憑證重用
# 3. 尋找配置錯誤
# 4. 提權與橫向移動
# 5. 追蹤達成目標的路徑
```

### 場景 4: CI/CD 整合

```yaml
# .github/workflows/security-scan.yml
name: Security Scan with Strix

on:
  push:
    branches: [ main, develop ]
  schedule:
    - cron: '0 2 * * *'  # 每天凌晨 2 點

jobs:
  security-scan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Install Strix
        run: pip install strix-pentest
      
      - name: Run Security Scan
        run: |
          strix scan --target ${{ secrets.STAGING_URL }} \
                     --type web \
                     --output strix-report.json
      
      - name: Upload Report
        uses: actions/upload-artifact@v2
        with:
          name: security-report
          path: strix-report.json
```

---

## 🔄 與其他工具比較

| 特性 | Strix | Nuclei | Burp Suite | Metasploit | 傳統手動測試 |
|------|-------|--------|------------|------------|--------------|
| **AI 驅動** | ✅ 完全自主 | ❌ | ❌ | ❌ | ❌ |
| **自動決策** | ✅ | ⚠️ 部分 | ⚠️ 部分 | ❌ | ❌ |
| **工具整合** | ✅ 多工具 | ⚠️ 單一 | ⚠️ 插件 | ⚠️ 模組 | ✅ 人工整合 |
| **學習曲線** | 🟢 低 | 🟡 中 | 🔴 高 | 🔴 高 | 🔴 非常高 |
| **速度** | 🟡 中等 | 🟢 快速 | 🟡 中等 | 🔴 慢 | 🔴 最慢 |
| **準確度** | 🟡 中-高 | 🟡 中 | 🟢 高 | 🟢 高 | 🟢 最高 |
| **報告品質** | 🟢 詳細 | 🟡 基礎 | 🟢 專業 | 🟡 技術性 | 🟢 可定制 |
| **成本** | 🟢 開源 | 🟢 開源 | 🔴 商業 | 🟢 開源 | 🟡 人力成本 |

### 使用建議

**適合使用 Strix 的情況:**
- ✅ 需要快速覆蓋多種測試場景
- ✅ 團隊安全人力不足
- ✅ 持續安全驗證（DevSecOps）
- ✅ 初步安全評估與漏洞發現
- ✅ 安全培訓與學習

**不適合單獨使用 Strix 的情況:**
- ❌ 需要極高準確度的合規測試
- ❌ 複雜的業務邏輯漏洞
- ❌ 需要深度人工分析的場景
- ❌ 無法接受 AI 誤判的關鍵系統

**最佳實踐:**
建議將 Strix 作為**初步掃描與自動化工具**，配合人工深度測試：

```
工作流程建議:
1. Strix 自動掃描 (快速覆蓋)
2. 人工審查 Strix 報告
3. 針對高風險項目進行深度手動測試
4. 使用專業工具驗證關鍵發現
```

---

## 💡 最佳實踐

### 1. 測試範圍管理

```bash
# 明確定義測試範圍
strix scan --target example.com \
           --in-scope "*.example.com,api.example.com" \
           --out-scope "prod.example.com,payment.example.com"

# 使用配置文件管理複雜範圍
cat > scope.yaml << EOF
in_scope:
  - "*.staging.example.com"
  - "192.168.1.0/24"
out_scope:
  - "*.prod.example.com"
  - "db.staging.example.com"
EOF

strix scan --scope-file scope.yaml
```

### 2. 速率限制與禮貌掃描

```bash
# 避免觸發 WAF 或造成服務中斷
strix scan --target example.com \
           --rate-limit 10  # 每秒最多 10 個請求
           --delay 100      # 請求間延遲 100ms
           --user-agent "Security-Scan/1.0 (contact: security@company.com)"
```

### 3. 結果過濾與優先級

```bash
# 只報告高危與嚴重漏洞
strix scan --target example.com \
           --min-severity high \
           --confidence medium

# 排除已知誤報
strix scan --target example.com \
           --exclude-findings findings-to-ignore.txt
```

### 4. 安全存儲憑證

```bash
# 使用環境變數
export STRIX_API_KEY="your-api-key"
export TARGET_AUTH_TOKEN="Bearer xxx"

strix scan --target example.com --auth-env TARGET_AUTH_TOKEN

# 或使用密鑰管理服務
strix scan --target example.com --auth-vault vault://secrets/target-creds
```

### 5. 多階段測試策略

```bash
# 階段 1: 快速偵察
strix recon --target example.com --output recon-phase1.json

# 階段 2: 基於偵察結果的目標掃描
strix scan --target-list recon-phase1.json --depth medium

# 階段 3: 針對發現的漏洞深度利用
strix exploit --findings scan-results.json --safe-mode
```

---

## 📚 參考資源

### 官方資源

- **官方網站**: https://www.strix.ai/
- **GitHub**: https://github.com/usestrix/strix
- **文檔**: https://docs.strix.ai/
- **社群**: https://discord.gg/strix (如有)

### 相關工具

- **HexStrike MCP**: AI 自主攻防架構 - [查看指南](./AI自主攻防架構-HexStrike-MCP完整指南.md)
- **Nuclei**: 基於模板的漏洞掃描器
- **Metasploit**: 滲透測試框架

### 學習資源

1. **AI 在網路安全的應用**
   - LLM 驅動的安全測試
   - 自主代理設計模式
   - 提示工程（Prompt Engineering）在安全領域

2. **自動化滲透測試**
   - 測試工作流設計
   - 工具鏈整合
   - 誤報處理與結果驗證

3. **負責任的安全研究**
   - 合法授權與測試範圍
   - 數據保護與隱私
   - 漏洞披露流程

---

## ⚠️ 使用注意事項

### 法律與倫理

1. **始終獲得授權**: 只對獲得明確書面授權的系統進行測試
2. **遵守測試範圍**: 嚴格限制在授權範圍內
3. **數據保護**: 妥善處理測試中發現的敏感數據
4. **負責任披露**: 遵循負責任的漏洞披露流程

### 技術限制

1. **AI 誤判**: AI 可能產生誤報或漏報，需人工驗證
2. **複雜邏輯**: 對業務邏輯漏洞的檢測能力有限
3. **資源消耗**: AI 模型調用可能產生 API 費用
4. **網路影響**: 大量測試可能影響目標系統性能

### 安全建議

1. **隔離測試環境**: 優先在測試環境進行
2. **備份數據**: 測試前確保數據已備份
3. **監控測試**: 實時監控測試過程與系統狀態
4. **保存證據**: 完整記錄測試過程與發現

---

## 🔄 更新日誌

- **2026-07-30**: 初始版本，加入工具簡介、安裝指南、實戰場景
- 待更新: 實際使用案例、進階配置、性能調優

---

**[📑 返回主筆記](../資安維運與漏洞總筆記.md)** | **[🤖 HexStrike MCP 指南](./AI自主攻防架構-HexStrike-MCP完整指南.md)** | **[⚔️ Nuclei + Metasploit 指南](./Nuclei-Metasploit-完整攻擊鏈指南.md)**
