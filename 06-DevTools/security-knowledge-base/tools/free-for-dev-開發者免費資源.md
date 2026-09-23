# free-for-dev - 開發者免費資源完整指南

> **最後更新**: 2026-07-30  
> **專案類型**: 開發者資源列表  
> **GitHub Stars**: 129k+ ⭐  
> **官方網站**: https://free-for.dev/  
> **GitHub**: https://github.com/ripienaar/free-for-dev

**[📑 返回主筆記](../資安維運與漏洞總筆記.md)**

---

## 📖 目錄

- [專案簡介](#專案簡介)
- [資安相關免費資源](#資安相關免費資源)
- [開發與測試工具](#開發與測試工具)
- [雲端與基礎設施](#雲端與基礎設施)
- [監控與日誌](#監控與日誌)
- [CI/CD 與 DevOps](#cicd-與-devops)
- [如何使用這個列表](#如何使用這個列表)
- [貢獻與維護](#貢獻與維護)

---

## 🎯 專案簡介

**free-for-dev** 是一個精心整理的列表，收集了**開發者可以免費使用的軟體（SaaS）、平台（PaaS）和基礎設施（IaaS）**服務。

### 核心特色

- ✅ **129k+ GitHub Stars** - 最受歡迎的開發者資源列表之一
- ✅ **持續更新** - 社群活躍維護，資源即時更新
- ✅ **分類清晰** - 60+ 個分類，涵蓋開發全流程
- ✅ **中文版本** - 提供繁體中文介面（https://free-for-dev.com/zh/）
- ✅ **免費層級明確** - 清楚標示每個服務的免費額度

### 涵蓋範圍

從圖片中可以看到主要分類：
- 💰 **域名** - ¥88/年
- 💰 **托管** - ¥128/年  
- 💰 **數據庫** - ¥150/年
- 💰 **監控/網絡/認證** - ¥80/年

但實際上，**這些服務都有免費方案**，正是 free-for-dev 要幫你找出來的！

---

## 🔒 資安相關免費資源

### 1. 安全掃描與漏洞檢測

#### **Snyk**
- **免費額度**: 無限次開源專案掃描
- **功能**: 
  - 依賴漏洞掃描
  - Container 鏡像掃描
  - IaC（Infrastructure as Code）安全檢查
- **適用場景**: CI/CD 整合、開源專案
- **連結**: https://snyk.io/

#### **GitGuardian**
- **免費額度**: 個人開發者免費
- **功能**:
  - 掃描 Git 倉庫中的密鑰洩露
  - 實時監控公開 GitHub commits
  - 支援 350+ 種密鑰類型
- **適用場景**: 防止 API Key、Token 洩露
- **連結**: https://www.gitguardian.com/

#### **Semgrep**
- **免費額度**: 開源專案免費
- **功能**:
  - 靜態代碼分析（SAST）
  - 自定義規則引擎
  - 支援 30+ 種程式語言
- **適用場景**: 代碼審查、安全規則檢查
- **連結**: https://semgrep.dev/

#### **OWASP Dependency-Check**
- **免費額度**: 完全免費開源
- **功能**:
  - 識別專案依賴中的已知漏洞
  - 支援 Java、.NET、Python、Ruby 等
  - 整合 NVD、CVE 數據庫
- **適用場景**: 供應鏈安全
- **連結**: https://owasp.org/www-project-dependency-check/

### 2. SSL/TLS 憑證

#### **Let's Encrypt**
- **免費額度**: 完全免費
- **功能**:
  - 90 天有效期 SSL/TLS 憑證
  - 自動續期
  - 支援萬用字元憑證
- **適用場景**: HTTPS 加密
- **連結**: https://letsencrypt.org/

#### **ZeroSSL**
- **免費額度**: 3 個免費憑證
- **功能**:
  - 90 天有效期
  - 管理介面友善
  - API 支援
- **適用場景**: 小型專案 HTTPS
- **連結**: https://zerossl.com/

### 3. 網頁應用防火牆（WAF）

#### **Cloudflare**
- **免費額度**: 
  - 無限頻寬
  - DDoS 保護
  - 基礎 WAF 規則
- **功能**:
  - CDN + WAF
  - SSL/TLS 加密
  - Bot 防護
- **適用場景**: 網站安全防護
- **連結**: https://www.cloudflare.com/

#### **Sucuri**
- **免費額度**: 基礎 CDN 與防火牆
- **功能**:
  - 網站防火牆
  - DDoS 緩解
  - 惡意軟體掃描
- **適用場景**: WordPress 網站防護
- **連結**: https://sucuri.net/

### 4. 身份驗證與授權

#### **Auth0**
- **免費額度**: 
  - 7,000 個活躍用戶
  - 無限次登入
- **功能**:
  - OAuth 2.0 / OpenID Connect
  - 社交登入（Google、GitHub 等）
  - 多因素認證（MFA）
- **適用場景**: 應用程式身份管理
- **連結**: https://auth0.com/

#### **Keycloak**
- **免費額度**: 完全免費開源
- **功能**:
  - SSO（單一登入）
  - 身份聯合
  - 用戶管理
- **適用場景**: 企業級身份管理
- **連結**: https://www.keycloak.org/

### 5. 密鑰管理

#### **Doppler**
- **免費額度**: 5 個用戶，無限密鑰
- **功能**:
  - 環境變數管理
  - 密鑰同步
  - 審計日誌
- **適用場景**: 團隊密鑰管理
- **連結**: https://www.doppler.com/

#### **Vault by HashiCorp**
- **免費額度**: 開源版本免費
- **功能**:
  - 密鑰儲存與加密
  - 動態密鑰生成
  - 租賃與更新
- **適用場景**: 企業級密鑰管理
- **連結**: https://www.vaultproject.io/

---

## 🛠️ 開發與測試工具

### 1. API 測試

#### **Postman**
- **免費額度**: 
  - 無限次 API 請求
  - 3 個活躍 API
  - 25 個模擬伺服器
- **功能**:
  - API 測試與文檔
  - 自動化測試
  - 團隊協作
- **適用場景**: API 開發與測試
- **連結**: https://www.postman.com/

#### **Hoppscotch**
- **免費額度**: 完全免費開源
- **功能**:
  - 網頁版 API 測試工具
  - WebSocket、GraphQL 支援
  - 輕量快速
- **適用場景**: 快速 API 測試
- **連結**: https://hoppscotch.io/

### 2. 網站性能測試

#### **GTmetrix**
- **免費額度**: 每日 20 次測試
- **功能**:
  - 網頁速度分析
  - 效能優化建議
  - 歷史數據追蹤
- **適用場景**: 網站性能優化
- **連結**: https://gtmetrix.com/

#### **WebPageTest**
- **免費額度**: 無限次測試
- **功能**:
  - 多地點測試
  - 詳細載入瀑布圖
  - 視頻回放
- **適用場景**: 深度性能分析
- **連結**: https://www.webpagetest.org/

---

## ☁️ 雲端與基礎設施

### 1. 雲端平台

#### **AWS Free Tier**
- **免費額度**: 
  - EC2: 750 小時/月（t2.micro）
  - S3: 5GB 儲存
  - Lambda: 100 萬次請求/月
- **期限**: 12 個月
- **連結**: https://aws.amazon.com/free/

#### **Google Cloud Platform**
- **免費額度**:
  - $300 美元試用額度（90 天）
  - 永久免費層級（小型 VM、儲存等）
- **連結**: https://cloud.google.com/free/

#### **Azure**
- **免費額度**:
  - $200 美元試用額度（30 天）
  - 25+ 項永久免費服務
- **連結**: https://azure.microsoft.com/free/

#### **Oracle Cloud**
- **免費額度**:
  - 2 個 VM（ARM）永久免費
  - 200GB 儲存
  - 10TB 流量/月
- **特色**: 永久免費層級最慷慨
- **連結**: https://www.oracle.com/cloud/free/

### 2. 容器與 Kubernetes

#### **Docker Hub**
- **免費額度**: 
  - 無限公開倉庫
  - 1 個私有倉庫
- **連結**: https://hub.docker.com/

#### **Render**
- **免費額度**:
  - 免費 Web 服務（有限制）
  - PostgreSQL 資料庫（1GB）
- **連結**: https://render.com/

---

## 📊 監控與日誌

### 1. 應用監控

#### **New Relic**
- **免費額度**: 
  - 100GB 數據/月
  - 1 個用戶
- **功能**:
  - APM（應用性能監控）
  - 基礎設施監控
  - 日誌管理
- **連結**: https://newrelic.com/

#### **Datadog**
- **免費額度**: 5 台主機，14 天數據保留
- **功能**:
  - 基礎設施監控
  - APM
  - 日誌分析
- **連結**: https://www.datadoghq.com/

### 2. 錯誤追蹤

#### **Sentry**
- **免費額度**: 
  - 5,000 個錯誤事件/月
  - 1 個用戶
- **功能**:
  - 錯誤追蹤與分析
  - 性能監控
  - 發佈追蹤
- **連結**: https://sentry.io/

#### **Rollbar**
- **免費額度**: 5,000 個事件/月
- **功能**:
  - 即時錯誤通知
  - 堆疊追蹤
  - 部署追蹤
- **連結**: https://rollbar.com/

### 3. 日誌管理

#### **Logtail (Better Stack)**
- **免費額度**: 1GB/月
- **功能**:
  - 結構化日誌
  - 即時搜尋
  - 告警
- **連結**: https://betterstack.com/logtail

---

## 🚀 CI/CD 與 DevOps

### 1. 持續整合

#### **GitHub Actions**
- **免費額度**: 
  - 2,000 分鐘/月（公開倉庫無限）
  - 500MB 儲存
- **連結**: https://github.com/features/actions

#### **GitLab CI/CD**
- **免費額度**: 
  - 400 分鐘/月
  - 5GB 儲存
- **連結**: https://about.gitlab.com/

#### **CircleCI**
- **免費額度**: 
  - 6,000 分鐘/月
  - 1 個並行任務
- **連結**: https://circleci.com/

### 2. 程式碼品質

#### **SonarCloud**
- **免費額度**: 開源專案免費
- **功能**:
  - 靜態代碼分析
  - 技術債務追蹤
  - 代碼覆蓋率
- **連結**: https://sonarcloud.io/

#### **Codecov**
- **免費額度**: 開源專案免費
- **功能**:
  - 代碼覆蓋率報告
  - CI 整合
  - Pull Request 註解
- **連結**: https://codecov.io/

---

## 💡 如何使用這個列表

### 1. 建立個人工具箱

根據你的需求，從 free-for-dev 中選擇合適的工具：

```
資安研究工具箱範例:
├── 漏洞掃描: Snyk + Semgrep
├── 密鑰管理: Doppler
├── 身份驗證: Auth0
├── WAF 防護: Cloudflare
├── 錯誤追蹤: Sentry
├── CI/CD: GitHub Actions
├── 雲端平台: Oracle Cloud (永久免費)
└── 監控告警: New Relic
```

### 2. 組合使用策略

**場景 1: 個人專案 / 學習**
- 優先選擇永久免費服務
- 使用開源替代方案
- 避免依賴單一平台

**場景 2: 早期新創公司**
- 利用雲端平台試用額度
- 選擇可擴展的免費層級
- 設定成本監控告警

**場景 3: 開源專案**
- 許多服務對開源專案完全免費
- 申請開源計畫（GitHub、GitLab 等）
- 展示開源徽章吸引貢獻

### 3. 注意事項

⚠️ **免費額度限制**
- 仔細閱讀免費層級的限制
- 設定用量告警避免超額
- 備份重要數據

⚠️ **服務穩定性**
- 免費服務可能隨時調整政策
- 重要專案考慮付費保障
- 準備遷移方案

⚠️ **資料隱私**
- 檢查服務的隱私政策
- 避免上傳敏感數據到免費服務
- 使用數據加密

---

## 🌟 熱門組合推薦

### 組合 1: 資安研究環境

```
基礎設施:
- Oracle Cloud (2 台永久免費 VM)
- Cloudflare (免費 CDN + WAF)
- Let's Encrypt (免費 SSL)

開發工具:
- GitHub (私有倉庫 + Actions)
- VS Code + Copilot (學生免費)
- Postman (API 測試)

安全工具:
- Snyk (依賴掃描)
- GitGuardian (密鑰掃描)
- Semgrep (代碼分析)

監控:
- New Relic (100GB/月)
- Sentry (錯誤追蹤)
- Logtail (日誌管理)

總成本: $0/月 💰
```

### 組合 2: CVE 監控系統（你的專案！）

```
基礎設施:
- Render (免費 Web 服務)
- 或 Railway (免費額度)

資料庫:
- MongoDB Atlas (512MB 免費)
- 或 Supabase (500MB PostgreSQL)

監控:
- Uptime Robot (50 個監控免費)
- Better Stack (告警管理)

CI/CD:
- GitHub Actions (自動部署)

成本: $0/月，完全免費運行！
```

---

## 📚 相關資源

### 官方連結

- **官方網站**: https://free-for.dev/
- **GitHub**: https://github.com/ripienaar/free-for-dev
- **中文版**: https://free-for-dev.com/zh/

### 類似資源

- **Awesome Open Source**: https://awesomeopensource.com/
- **Free Developer Stuff**: https://freestuff.dev/
- **Student Developer Pack**: https://education.github.com/pack

### 其他工具指南

- 🤖 [Strix - AI 滲透測試工具](./Strix-AI滲透測試工具.md)
- 🤖 [HexStrike MCP - AI 自主攻防](./AI自主攻防架構-HexStrike-MCP完整指南.md)
- ⚔️ [Nuclei + Metasploit 攻擊鏈](./Nuclei-Metasploit-完整攻擊鏈指南.md)

---

## 🤝 貢獻與維護

### 如何貢獻到 free-for-dev

1. Fork 專案
2. 新增或更新服務資訊
3. 提交 Pull Request
4. 等待社群審核

### 維護你的工具箱

建議定期（每季）檢查：
- ✅ 免費額度是否有變化
- ✅ 服務是否仍然可用
- ✅ 有無更好的替代方案
- ✅ 更新工具版本

---

## 🎯 總結

**free-for-dev** 是開發者和資安研究者的寶庫！

**核心價值:**
- 💰 節省成本 - 合理使用免費資源可以省下數千元/年
- 🚀 快速啟動 - 不需信用卡即可開始實驗
- 🎓 學習資源 - 接觸企業級工具和服務
- 🔧 生產可用 - 許多服務的免費層級足夠小型專案使用

**建議:**
1. 收藏 https://free-for.dev/ 網站
2. Star GitHub 專案持續關注更新
3. 根據需求建立你的免費工具箱
4. 分享給團隊成員

**記住:** 免費不等於低質量，許多世界級服務都提供慷慨的免費層級！

---

**[📑 返回主筆記](../資安維運與漏洞總筆記.md)** | **[🤖 Strix AI 工具](./Strix-AI滲透測試工具.md)** | **[🔧 Burp Suite 手冊](./Burp-Suite-實戰使用手冊.md)**
