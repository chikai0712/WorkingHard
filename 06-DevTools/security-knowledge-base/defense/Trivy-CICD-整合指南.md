# Trivy 安全掃描 CI/CD 整合指南

> **目標受眾**：開發團隊、DevOps 工程師、資安團隊  
> **目的**：在不影響開發速度的前提下，提升軟體供應鏈安全性

---

## 📋 為什麼需要 Trivy？

### 業界現況
- **OWASP A03:2021 軟體供應鏈失效** 是 2021 年新進榜的高風險項目
- 2023 年平均每個應用程式有 **49 個已知漏洞**（來源：Snyk 2023 State of Open Source Security）
- Log4Shell、Spring4Shell 等零日漏洞造成全球性資安事件

### Trivy 的優勢
| 特性 | 說明 |
|------|------|
| 🚀 **快速掃描** | 平均 30 秒內完成一次完整掃描 |
| 🎯 **全方位偵測** | 涵蓋套件漏洞、容器映像、IaC 設定錯誤 |
| 💰 **零成本** | 開源工具，無授權費用 |
| 🔧 **易整合** | 支援所有主流 CI/CD 平台 |

---

## 🏗️ CI/CD 整合架構

### 整合點選擇

```
開發流程                 Trivy 掃描點                     影響程度
─────────────────────────────────────────────────────────────
本地開發 commit      →  [可選] Pre-commit Hook          低（開發者可選擇啟用）
   ↓
Pull Request         →  ✅ PR 階段掃描（必要）           中（阻擋有漏洞的 PR）
   ↓
Merge to main/dev    →  ✅ 主分支掃描（必要）            低（只發告警）
   ↓
Build Docker Image   →  ✅ 容器映像掃描（必要）          高（阻擋嚴重漏洞映像）
   ↓
Deploy to Staging    →  ✅ 部署前掃描（必要）            中（可自動修復部分問題）
   ↓
Deploy to Production →  ✅ 部署前掃描 + 人工審核（必要）  高（需資安批准）
```

---

## 🔧 技術實作：各平台配置範例

### 1️⃣ GitHub Actions（推薦配置）

**檔案路徑**：`.github/workflows/trivy-scan.yml`

```yaml
name: Trivy Security Scan

on:
  pull_request:
    branches: [main, develop]
  push:
    branches: [main, develop]

jobs:
  trivy-scan:
    runs-on: ubuntu-latest
    permissions:
      contents: read
      security-events: write  # 用於上傳 SARIF 到 GitHub Security
    
    steps:
      - name: Checkout code
        uses: actions/checkout@v4

      # 掃描程式碼依賴（package.json, go.mod, requirements.txt 等）
      - name: Run Trivy vulnerability scanner in repo mode
        uses: aquasecurity/trivy-action@master
        with:
          scan-type: 'fs'
          scan-ref: '.'
          format: 'sarif'
          output: 'trivy-results.sarif'
          severity: 'CRITICAL,HIGH'
          exit-code: '1'  # 發現漏洞時失敗（阻擋 PR merge）

      - name: Upload Trivy results to GitHub Security tab
        uses: github/codeql-action/upload-sarif@v3
        if: always()
        with:
          sarif_file: 'trivy-results.sarif'

      # 掃描 Docker 映像（如果專案有建置容器）
      - name: Build Docker image
        if: hashFiles('Dockerfile') != ''
        run: docker build -t myapp:${{ github.sha }} .

      - name: Run Trivy scanner on Docker image
        if: hashFiles('Dockerfile') != ''
        uses: aquasecurity/trivy-action@master
        with:
          scan-type: 'image'
          image-ref: 'myapp:${{ github.sha }}'
          format: 'table'
          severity: 'CRITICAL,HIGH'
          exit-code: '1'
```

**對開發者的影響**：
- ✅ **PR 階段自動檢查**：發現 CRITICAL/HIGH 漏洞時，PR 無法 merge
- ✅ **即時通知**：漏洞報告直接顯示在 PR 頁面的 "Files changed" 區域
- ✅ **Zero-Day 防護**：Trivy 每 6 小時更新漏洞資料庫

---

### 2️⃣ GitLab CI/CD

**檔案路徑**：`.gitlab-ci.yml`

```yaml
stages:
  - test
  - build
  - security

trivy-fs-scan:
  stage: test
  image: aquasec/trivy:latest
  script:
    - trivy fs --exit-code 1 --severity CRITICAL,HIGH --format json --output trivy-report.json .
  artifacts:
    reports:
      container_scanning: trivy-report.json
    when: always
  only:
    - merge_requests
    - main

trivy-image-scan:
  stage: security
  image: aquasec/trivy:latest
  services:
    - docker:dind
  script:
    - docker pull $CI_REGISTRY_IMAGE:$CI_COMMIT_SHA
    - trivy image --exit-code 1 --severity CRITICAL --format json $CI_REGISTRY_IMAGE:$CI_COMMIT_SHA
  dependencies:
    - build-docker  # 確保映像已建置
  only:
    - main
```

---

### 3️⃣ Jenkins Pipeline

**檔案路徑**：`Jenkinsfile`

```groovy
pipeline {
    agent any
    
    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }
        
        stage('Trivy Scan - Dependencies') {
            steps {
                script {
                    sh '''
                        docker run --rm -v $WORKSPACE:/workspace \
                        aquasec/trivy:latest fs --exit-code 1 \
                        --severity CRITICAL,HIGH \
                        --format table /workspace
                    '''
                }
            }
        }
        
        stage('Build Docker Image') {
            steps {
                sh 'docker build -t myapp:${BUILD_NUMBER} .'
            }
        }
        
        stage('Trivy Scan - Container Image') {
            steps {
                script {
                    sh '''
                        docker run --rm -v /var/run/docker.sock:/var/run/docker.sock \
                        aquasec/trivy:latest image --exit-code 1 \
                        --severity CRITICAL \
                        myapp:${BUILD_NUMBER}
                    '''
                }
            }
        }
    }
    
    post {
        failure {
            emailext (
                subject: "Security Scan Failed: ${env.JOB_NAME} - ${env.BUILD_NUMBER}",
                body: "Trivy detected critical vulnerabilities. Check console output.",
                to: "security-team@company.com, dev-team@company.com"
            )
        }
    }
}
```

---

## 📊 對開發團隊的影響分析

### ✅ 正面影響

| 項目 | 說明 | 預估效益 |
|------|------|---------|
| **提早發現漏洞** | 在開發階段就攔截高風險套件，避免上 Production 後才緊急修補 | 減少 80% 緊急 Hotfix |
| **自動化審核** | 不需手動檢查 CVE 清單，CI/CD 自動完成 | 節省每週 4 小時人力 |
| **符合合規要求** | 滿足 ISO 27001、SOC 2、PCI-DSS 對軟體供應鏈的要求 | 通過稽核更容易 |
| **降低技術債** | 強制定期更新依賴套件，避免累積過多老舊套件 | 減少 60% 套件債務 |

### ⚠️ 潛在影響與解決方案

| 可能問題 | 影響 | 解決方案 |
|---------|------|---------|
| **CI/CD 執行時間增加** | +30 秒 ~ 2 分鐘 | • 使用快取加速<br>• 只在 PR 和 main 分支執行<br>• 分階段掃描（開發環境寬鬆，Production 嚴格） |
| **誤報（False Positive）** | 某些漏洞實際不影響專案 | • 使用 `.trivyignore` 排除已評估風險<br>• 記錄排除原因（需資安審核） |
| **阻擋正常部署** | 發現 CRITICAL 漏洞時無法部署 | • 建立「緊急放行」機制（需主管+資安雙簽核）<br>• 優先使用有安全修補的套件版本 |
| **學習曲線** | 開發者需理解 CVE 報告 | • 提供內部培訓（1 小時 Workshop）<br>• 建立 Slack #security-help 頻道快速支援 |

---

## 🎯 建議的漸進式導入計畫

### Phase 1：觀察期（第 1-2 週）

```yaml
# 只掃描但不阻擋，收集數據
exit-code: '0'  # 不會讓 CI 失敗
severity: 'CRITICAL,HIGH,MEDIUM'
```

**目標**：
- 了解專案目前有多少漏洞
- 統計最常見的漏洞類型
- 評估修復成本

### Phase 2：軟性限制（第 3-4 週）

```yaml
# 只阻擋 CRITICAL 漏洞
exit-code: '1'
severity: 'CRITICAL'
```

**目標**：
- 阻擋最嚴重的漏洞
- 建立修復 SOP
- 訓練開發團隊處理流程

### Phase 3：正式上線（第 5 週起）

```yaml
# 阻擋 CRITICAL + HIGH 漏洞
exit-code: '1'
severity: 'CRITICAL,HIGH'
```

**目標**：
- 全面實施安全閘門
- 建立例外處理流程
- 持續優化掃描規則

---

## 🛠️ 實戰案例：如何處理掃描結果

### 範例 1：發現 CRITICAL 漏洞

**Trivy 報告**：
```
package-lock.json (npm)
===========================
Total: 1 (CRITICAL: 1)

┌─────────────┬────────────────┬──────────┬───────────────────┬───────────────┐
│  Library    │ Vulnerability  │ Severity │ Installed Version │ Fixed Version │
├─────────────┼────────────────┼──────────┼───────────────────┼───────────────┤
│ axios       │ CVE-2023-45857 │ CRITICAL │ 0.21.1            │ 1.6.0         │
└─────────────┴────────────────┴──────────┴───────────────────┴───────────────┘
```

**開發者處理步驟**：

1. **確認影響範圍**
   ```bash
   # 查看哪些檔案使用了 axios
   grep -r "axios" src/
   ```

2. **升級套件**
   ```bash
   npm install axios@1.6.0
   npm audit fix
   ```

3. **執行測試**
   ```bash
   npm test
   npm run e2e
   ```

4. **重新觸發 CI/CD**
   ```bash
   git add package-lock.json
   git commit -m "fix: upgrade axios to 1.6.0 (CVE-2023-45857)"
   git push
   ```

---

### 範例 2：無法立即修復的漏洞

**情境**：套件作者尚未釋出修補版本

**處理流程**：

1. **風險評估**（由資安團隊協助）
   - 漏洞是否可被實際利用？
   - 是否有其他緩解措施（WAF、Network Policy）？

2. **建立豁免記錄**

**檔案路徑**：`.trivyignore`
```
# CVE-2023-XXXXX: lodash prototype pollution
# 風險評估：應用程式未使用受影響的 _.merge() 函數
# 核准人：資安主管 John Doe（2024-01-15）
# 複查日期：2024-02-15
CVE-2023-XXXXX
```

3. **設定追蹤提醒**
   - 在 JIRA/Linear 建立 Ticket
   - 每週檢查套件更新狀態

---

## 📈 成功指標（KPI）

導入 Trivy 後，追蹤以下指標：

| 指標 | 目標值 | 測量方式 |
|------|--------|---------|
| **平均漏洞修復時間** | < 7 天 | 從 Trivy 發現到 PR merge 的時間 |
| **CRITICAL 漏洞數量** | 0 個 | Production 環境絕不允許 CRITICAL 漏洞 |
| **CI/CD 額外耗時** | < 2 分鐘 | 加入 Trivy 前後的 Pipeline 時間差 |
| **誤報率** | < 5% | 被標記為 False Positive 的比例 |
| **開發者滿意度** | ≥ 4/5 分 | 季度開發者調查問卷 |

---

## 🤝 跨團隊協作分工

| 角色 | 職責 |
|------|------|
| **DevOps 團隊** | • 設定 CI/CD Pipeline<br>• 維護 Trivy 版本更新<br>• 優化掃描效能 |
| **開發團隊** | • 修復掃描發現的漏洞<br>• 更新依賴套件<br>• 提交豁免申請（需附風險評估） |
| **資安團隊** | • 審核豁免申請<br>• 定期檢視整體漏洞趨勢<br>• 提供修復建議與培訓 |
| **專案經理** | • 在 Sprint Planning 時預留漏洞修復時間<br>• 平衡功能開發與安全債務 |

---

## 💬 向開發團隊說明的腳本範例

### 團隊會議開場白

> "各位開發夥伴好，今天想跟大家討論一個提升程式碼安全性的計畫。
>
> 大家可能知道最近業界有很多供應鏈攻擊事件，像是 Log4Shell 造成全球數百萬系統受影響。為了避免我們也踩到這類地雷，我們計畫在 CI/CD 中整合 **Trivy 安全掃描工具**。
>
> ### 對你們的好處：
> - ✅ **提早發現問題**：在開發階段就知道哪些套件有漏洞，不用等上線後才被資安部門打槍
> - ✅ **自動化檢查**：不需手動查 CVE 資料庫，Trivy 會自動幫你比對
> - ✅ **減少救火**：避免半夜被叫起來處理生產環境的緊急漏洞
>
> ### 實際影響：
> - ⏱️ CI/CD 會多花 30 秒到 2 分鐘（我們會持續優化）
> - 🚫 如果偵測到 CRITICAL 漏洞，PR 會被阻擋（但我們會提供修復指引）
> - 📚 可能需要花一點時間學習如何解讀報告（我們會辦 Workshop）
>
> ### 導入計畫：
> 我們會分三階段推進，前兩週先以「觀察模式」運行，不會阻擋任何部署，讓大家熟悉工具。有任何問題都可以在 #security-help 頻道發問，資安團隊會即時支援。
>
> 大家有什麼疑慮或建議嗎？"

---

## 🔗 延伸資源

- [Trivy 官方文件](https://aquasecurity.github.io/trivy/)
- [OWASP Dependency-Check vs Trivy 比較](https://owasp.org/www-community/Vulnerability_Scanning_Tools)
- [GitHub Advanced Security 整合指南](https://docs.github.com/en/code-security)
- [NIST 軟體供應鏈安全框架 SSDF](https://csrc.nist.gov/Projects/ssdf)

---

**文件維護**：資安團隊  
**最後更新**：2026-07-29  
**版本**：v1.0
