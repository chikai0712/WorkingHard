# OWASP A05:2021 - 配置安全不當與 XXE 完整指南

> **版本**: v1.0  
> **最後更新**: 2026-07-26  
> **風險等級**: HIGH（最常見的安全問題之一）

**[📑 返回索引總表](../導覽索引.md)** | **[📘 主筆記](../資安維運與漏洞總筆記.md)**

---

## 📖 目錄

- [配置安全不當](#配置安全不當)
  - [核心概念](#核心概念)
  - [常見風險點](#常見風險點)
  - [真實案例](#真實案例)
  - [防禦措施](#防禦措施)
- [XXE 外部實體注入](#xxe-外部實體注入)
  - [攻擊原理](#攻擊原理)
  - [實戰場景](#實戰場景)
  - [防禦方法](#防禦方法)
- [漏洞組合攻擊](#漏洞組合攻擊)

---

## 配置安全不當

> **核心觀念**：許多嚴重的資安事故，並不需要多高深的漏洞利用技術，而是源於最基礎的配置疏忽。

### 核心概念

**配置安全不當（Security Misconfiguration）**是網路上最常見的安全漏洞之一，在 OWASP Top 10:2021 中排名第 5 位。

#### 定義

配置安全不當是指系統、框架、應用程式或資料庫因為不安全的配置而產生的安全風險，多半源自於：

```
❌ 不安全的預設設定
❌ 未刪除的臨時配置
❌ 未適當設定的 HTTP 標頭
❌ 過於詳細的錯誤訊息洩漏
❌ 未更新的過時組件
```

---

### 常見風險點

| 風險類型 | 說明 | 危害程度 | 常見場景 |
|---------|------|:--------:|---------|
| **預設帳密未修改** | 保留 admin/admin、root/root | 🔴 極高 | 路由器、Tomcat、ActiveMQ |
| **不必要的功能啟用** | 預設範例頁面、Debug 模式 | 🟠 高 | 測試頁面、範例程式 |
| **軟體過期** | 未安裝安全更新與修補程式 | 🟠 高 | 老舊版本的 Struts2、WebLogic |
| **缺乏安全加固** | 未依官方建議進行強化 | 🟡 中 | 預設配置直接上線 |
| **詳細錯誤訊息** | 洩漏資料庫結構、檔案路徑 | 🟡 中 | Stack Trace、SQL Error |
| **未禁用的組件** | XML 外部實體、目錄瀏覽 | 🟠 高 | XXE、Directory Listing |

---

### 真實案例

#### 案例 1：Apache Tomcat 弱口令與配置不當

**漏洞場景**：
```
目標：http://target.com:8080/manager/html
預設帳密：admin / admin（或 tomcat / tomcat）
```

**攻擊流程**：

```
步驟1：掃描發現 Tomcat 管理介面開放
步驟2：嘗試預設密碼 admin/admin
步驟3：登入成功 → 獲得管理員權限
步驟4：部署惡意 WAR 檔案
步驟5：Getshell → 伺服器完全控制
```

**實際危害**：
- ✅ 直接取得最高管理權限
- ✅ 啟動/停止服務
- ✅ 部署 Webshell
- ✅ 存取敏感資料（身份證號、存摺號、用戶個資）
- ✅ 橫向移動到內網

**真實截圖說明**：
```
http://target:9200/
├─ 使用預設密碼成功登入
├─ 看到完整的用戶資料表
├─ 包含：身份證號、存摺號、手機號
└─ 可直接匯出或刪除資料
```

---

#### 案例 2：Apache ActiveMQ 訊息中間件漏洞

**基本資訊**：
```
服務：Apache ActiveMQ
預設端口：8161（Web Console）
預設帳密：admin / admin
```

**漏洞組合**：

| 漏洞類型 | CVE 編號 | 說明 |
|---------|---------|------|
| **弱口令** | - | 預設密碼 admin/admin |
| **未授權存取** | - | 允許匿名連線 |
| **實體路徑洩漏** | - | 錯誤訊息顯示檔案路徑 |
| **任意檔案上傳** | - | PUT 方法未限制 |
| **反序列化漏洞** | CVE-2015-5254 | 遠端代碼執行 |
| **資訊洩漏** | CVE-2017-15709 | 敏感資訊外洩 |

**攻擊範例**：

```bash
# 1. 掃描服務
nmap -p 8161 target.com

# 2. 訪問 Web Console
http://target.com:8161/admin/

# 3. 使用預設密碼登入
Username: admin
Password: admin

# 4. 利用反序列化漏洞（CVE-2015-5254）
# 上傳惡意序列化物件
# 觸發遠端代碼執行
```

---

#### 案例 3：Apache Struts2 配置不當與已知漏洞

**Struts2 漏洞目錄**（部分）：

| 編號 | 漏洞類型 | 影響版本 | CVE |
|------|---------|---------|-----|
| **S2-001** | 遠代碼執行（OGNL） | < 2.0.8 | - |
| **S2-002** | XSS（標籤屬性） | < 2.0.11 | - |
| **S2-003** | XWork ParameterInterceptor OGNL | < 2.0.12 | - |
| **S2-004** | 目錄遍歷 | < 2.1.2 | - |
| **S2-005** | XWork ParameterInterceptor 遠程執行 | 2.0-2.1.8.1 | CVE-2010-1870 |
| **S2-007** | 用戶輸入驗證繞過 | < 2.2.3 | CVE-2012-0838 |
| **S2-008** | 多個關鍵詞繞過 | 2.1-2.3.1 | CVE-2012-0391 |
| **S2-009** | ParameterInterceptor 遠程執行 | < 2.3.1.1 | CVE-2011-3923 |
| **S2-010** | CSRF 與錯誤頁面 | < 2.2.3 | - |

**攻擊場景**：
```
組織使用過時的 Struts 2 版本（如 2.3.1）
→ 存在多個已知的遠端代碼執行漏洞
→ 攻擊者查詢 S2-009 Exploit
→ 發送惡意 OGNL 表達式
→ 遠端代碼執行 → Getshell
```

**真實攻擊 Payload**：
```java
// S2-009 OGNL 注入範例
%{(#context["xwork.MethodAccessor.denyMethodExecution"]=false)(#_memberAccess["allowStaticMethodAccess"]=true)(@java.lang.Runtime@getRuntime().exec('whoami'))}
```

---

### 常見預設密碼清單

以下是各大廠商網路設備歷史上常見的預設帳密：

| 廠商 | 設備類型 | 預設帳號 | 預設密碼 |
|------|---------|---------|---------|
| **神州數碼** | 路由器/交換機 | admin | admin |
| **華為** | 路由器/交換機 | admin | admin |
| **華碩** | 路由器 | admin | admin |
| **阿爾卡特（Alcatel）** | 交換機 | admin | switch |
| **Tomcat** | Web 伺服器 | admin | admin |
| | | tomcat | tomcat |
| **ActiveMQ** | 訊息中間件 | admin | admin |
| **WebLogic** | 應用伺服器 | weblogic | weblogic |
| **JBoss** | 應用伺服器 | admin | admin |
| **MongoDB** | 資料庫 | - | 無密碼（預設） |
| **Redis** | 快取資料庫 | - | 無密碼（預設） |
| **MySQL** | 資料庫 | root | root / 空密碼 |

⚠️ **安全提醒**：系統上線後第一件事就是修改所有預設密碼！

---

### 防禦措施

#### 1. 部署前檢查清單

```
□ 移除所有預設帳號與密碼
□ 關閉不必要的服務與功能
□ 刪除範例程式碼與測試頁面
□ 禁用目錄瀏覽（Directory Listing）
□ 關閉詳細錯誤訊息（僅顯示通用錯誤）
□ 設定正確的檔案權限
□ 啟用 HTTPS 並配置安全的 TLS
□ 設定安全的 HTTP 標頭（CSP、HSTS、X-Frame-Options）
```

#### 2. 最小化平台（Minimalism）

**原則**：搭建不含任何不必要功能、組件、說明文件與範例程式碼的系統。

```bash
# Apache Tomcat 加固範例

# 1. 刪除預設應用
rm -rf webapps/docs
rm -rf webapps/examples
rm -rf webapps/host-manager
rm -rf webapps/manager  # 或強制要求強密碼

# 2. 禁用目錄瀏覽
# 在 web.xml 中設定
<init-param>
    <param-name>listings</param-name>
    <param-value>false</param-value>
</init-param>

# 3. 自訂錯誤頁面
# 在 web.xml 中設定
<error-page>
    <error-code>404</error-code>
    <location>/error.jsp</location>
</error-page>

# 4. 隱藏版本資訊
# 修改 server.xml
<Connector ... server="Apache" />
```

#### 3. 安全加固手冊

依照官方安全手冊進行系統加固：

| 系統/框架 | 官方加固指南 |
|----------|-------------|
| **Tomcat** | [Apache Tomcat Security Considerations](https://tomcat.apache.org/tomcat-9.0-doc/security-howto.html) |
| **Nginx** | [Nginx Security Advisories](https://nginx.org/en/security_advisories.html) |
| **Apache** | [Apache Security Tips](https://httpd.apache.org/docs/2.4/misc/security_tips.html) |
| **JBoss** | Red Hat JBoss Security Guide |
| **WebLogic** | Oracle WebLogic Security Hardening |

#### 4. 強化密碼策略

**密碼要求**：
```
✅ 最少 12 個字元
✅ 包含大小寫字母、數字、特殊符號
✅ 不使用常見字典單詞
✅ 定期更換（每 90 天）
✅ 啟用多因子驗證（MFA）
```

**範例**：
```bash
# 不安全
admin / admin

# 安全
Admin@2026!SecurePass#Tomcat
```

#### 5. 持續監控與更新

```bash
# 訂閱安全公告
- CVE 資料庫：https://cve.mitre.org/
- NVD：https://nvd.nist.gov/
- 廠商安全公告

# 使用漏洞掃描工具
- Nessus
- OpenVAS
- Nikto（Web 伺服器）
- OWASP Dependency-Check（依賴套件）

# 定期更新
apt update && apt upgrade  # Debian/Ubuntu
yum update                 # CentOS/RHEL
```

---

## XXE 外部實體注入

> **XXE（XML External Entity Injection）**是配置不當的常見衍生漏洞

### 核心概念

**XXE 漏洞成因**：
```
應用程式解析 XML 輸入時
+ 解析器預設允許引入外部實體（External Entity）
+ 未禁用 DTD（Document Type Definition）
= 攻擊者可植入惡意 XML 代碼
```

### 攻擊原理

#### 1. XML 基礎結構

正常的 XML 文件：
```xml
<?xml version="1.0"?>
<user>
    <name>John</name>
    <email>john@example.com</email>
</user>
```

#### 2. 外部實體定義

攻擊者注入惡意 DTD：
```xml
<?xml version="1.0"?>
<!DOCTYPE foo [
    <!ENTITY xxe SYSTEM "file:///etc/passwd">
]>
<user>
    <name>&xxe;</name>
    <email>attacker@evil.com</email>
</user>
```

**執行流程**：
```
1. XML 解析器遇到 <!ENTITY xxe SYSTEM "file:///etc/passwd">
2. 解析器嘗試讀取 /etc/passwd 檔案
3. 將檔案內容替換到 &xxe; 位置
4. 回傳給攻擊者
```

---

### 實戰場景

#### 場景 1：讀取敏感檔案

**攻擊 Payload**：
```xml
<?xml version="1.0"?>
<!DOCTYPE foo [
    <!ENTITY xxe SYSTEM "file:///etc/passwd">
]>
<userInfo>
    <username>&xxe;</username>
</userInfo>
```

**伺服器回應**：
```
root:x:0:0:root:/root:/bin/bash
daemon:x:1:1:daemon:/usr/sbin:/usr/sbin/nologin
www-data:x:33:33:www-data:/var/www:/usr/sbin/nologin
...
```

#### 場景 2：內網探測（SSRF）

```xml
<?xml version="1.0"?>
<!DOCTYPE foo [
    <!ENTITY xxe SYSTEM "http://192.168.1.1:8080/admin">
]>
<request>
    <data>&xxe;</data>
</request>
```

**用途**：
- 探測內網存活主機
- 訪問內網服務（如 Redis、MySQL）
- 繞過防火牆限制

#### 場景 3：拒絕服務（DoS）

**Billion Laughs Attack**：
```xml
<?xml version="1.0"?>
<!DOCTYPE lolz [
    <!ENTITY lol "lol">
    <!ENTITY lol2 "&lol;&lol;&lol;&lol;&lol;&lol;&lol;&lol;&lol;&lol;">
    <!ENTITY lol3 "&lol2;&lol2;&lol2;&lol2;&lol2;&lol2;&lol2;&lol2;&lol2;&lol2;">
    <!ENTITY lol4 "&lol3;&lol3;&lol3;&lol3;&lol3;&lol3;&lol3;&lol3;&lol3;&lol3;">
]>
<lolz>&lol4;</lolz>
```

**效果**：指數級增長，耗盡伺服器記憶體

---

### 防禦方法

#### 1. 禁用外部實體

**PHP (libxml)**：
```php
<?php
// 禁用外部實體載入
libxml_disable_entity_loader(true);

// 或使用安全的解析選項
$dom = new DOMDocument();
$dom->loadXML($xml, LIBXML_NOENT | LIBXML_DTDLOAD | LIBXML_DTDATTR);
?>
```

**Java**：
```java
// 禁用 DTD
DocumentBuilderFactory dbf = DocumentBuilderFactory.newInstance();
dbf.setFeature("http://apache.org/xml/features/disallow-doctype-decl", true);
dbf.setFeature("http://xml.org/sax/features/external-general-entities", false);
dbf.setFeature("http://xml.org/sax/features/external-parameter-entities", false);
dbf.setFeature("http://apache.org/xml/features/nonvalidating/load-external-dtd", false);
dbf.setXIncludeAware(false);
dbf.setExpandEntityReferences(false);
```

**Python**：
```python
from lxml import etree

# 使用安全的解析器
parser = etree.XMLParser(resolve_entities=False, no_network=True)
tree = etree.parse(xml_file, parser)
```

**.NET**：
```csharp
// 禁用 DTD 處理
XmlReaderSettings settings = new XmlReaderSettings();
settings.DtdProcessing = DtdProcessing.Prohibit;
settings.XmlResolver = null;

using (XmlReader reader = XmlReader.Create(stream, settings))
{
    // 安全地解析 XML
}
```

#### 2. 使用 JSON 替代 XML

如果不是必須使用 XML，改用 JSON：
```json
{
    "username": "john",
    "email": "john@example.com"
}
```

JSON 不支援外部實體，天生免疫 XXE。

#### 3. 輸入驗證

```php
// 白名單驗證
$allowed_tags = ['user', 'name', 'email'];

// 檢查是否包含 DOCTYPE 或 ENTITY
if (preg_match('/(DOCTYPE|ENTITY)/i', $xml)) {
    die('Invalid XML format');
}
```

---

## 漏洞組合攻擊

### 配置不當 + XXE 組合利用

**攻擊鏈**：
```
步驟1：發現 WebLogic 使用預設密碼
步驟2：登入管理介面
步驟3：發現 XML 上傳功能
步驟4：上傳包含 XXE Payload 的 XML
步驟5：讀取 /etc/passwd
步驟6：讀取 WebLogic 配置檔（包含資料庫密碼）
步驟7：使用資料庫密碼連線內網資料庫
步驟8：完整控制系統
```

---

## 藍隊防禦與偵測

### SIEM 規則

#### 偵測配置不當

```spl
# Splunk：偵測預設密碼登入嘗試
index=webapp sourcetype=auth_log
| search (username="admin" AND password="admin") 
   OR (username="root" AND password="root")
   OR (username="tomcat" AND password="tomcat")
| stats count by src_ip, username
| where count > 0
| eval threat_level="CRITICAL"
```

#### 偵測 XXE 攻擊

```spl
# Splunk：偵測 XXE 攻擊特徵
index=webapp sourcetype=access_log
| regex _raw="(<!DOCTYPE|<!ENTITY|SYSTEM\s+['\"]file://)"
| stats count by src_ip, uri
| where count > 1
| eval threat_level="HIGH"
```

### WAF 規則

```nginx
# ModSecurity：阻擋 XXE
SecRule REQUEST_BODY "@rx (?:<!DOCTYPE|<!ENTITY|SYSTEM)" \
    "id:1003,phase:2,deny,status:403,msg:'XXE Attack Detected'"

# 阻擋預設密碼登入
SecRule ARGS:password "@rx ^(admin|root|password|123456)$" \
    "id:1004,phase:2,deny,status:403,msg:'Weak Password Detected'"
```

---

## 檢查清單

### 配置安全檢查

```
□ 所有預設密碼已修改
□ 不必要的服務已關閉
□ 範例程式與文件已刪除
□ 軟體已更新到最新版本
□ 錯誤訊息已通用化（不洩漏細節）
□ 已套用官方安全加固手冊
□ 已設定安全的 HTTP 標頭
□ 已啟用日誌記錄與監控
□ 已進行漏洞掃描
□ 已建立變更管理流程
```

### XXE 防禦檢查

```
□ 已禁用 XML 外部實體
□ 已禁用 DTD 處理
□ 考慮改用 JSON
□ 已實施輸入驗證
□ 已部署 WAF 規則
□ 已建立 SIEM 偵測規則
```

---

## 📚 參考資源

- [OWASP Top 10:2021 - A05:Security Misconfiguration](https://owasp.org/Top10/A05_2021-Security_Misconfiguration/)
- [OWASP XXE Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/XML_External_Entity_Prevention_Cheat_Sheet.html)
- [CWE-611: Improper Restriction of XML External Entity Reference](https://cwe.mitre.org/data/definitions/611.html)
- [Apache Tomcat Security Considerations](https://tomcat.apache.org/tomcat-9.0-doc/security-howto.html)

---

## 補充：身份驗證與會話管理安全

> 配置不當常伴隨著弱身份驗證機制

### 可能出現的風險點

| 風險類型 | 說明 | 嚴重程度 | 範例 |
|---------|------|:--------:|------|
| **允許暴力破解** | 無登入失敗次數限制 | 🔴 極高 | 可無限次嘗試密碼 |
| **弱密碼** | 允許簡單或眾所周知的密碼 | 🔴 極高 | admin/123456、admin/admin |
| **明文或弱加密** | 密碼以明文或弱散列儲存 | 🔴 極高 | MD5、SHA1 |
| **缺少或失效的 MFA** | 無多因素身份驗證 | 🟠 高 | 僅依賴密碼 |
| **會話ID暴露** | Session ID 出現在 URL 中 | 🟠 高 | `?sessionid=abc123` |
| **密碼洩露** | 密碼資料庫外洩 | 🔴 極高 | 未加鹽的雜湊 |
| **會話超時過長** | Session 不會過期 | 🟡 中 | 永久有效的 Token |

### 防禦措施

#### 1. 實施多因素身份驗證（MFA）

**目的**：防止自動化攻擊、憑證填充、暴力破解與被盜憑證再利用。

```python
# Python Flask 範例
from flask import Flask, session, request
import pyotp

app = Flask(__name__)

@app.route('/login', methods=['POST'])
def login():
    username = request.form['username']
    password = request.form['password']
    otp = request.form['otp']
    
    # 1. 驗證帳號密碼
    if verify_password(username, password):
        # 2. 驗證 OTP（TOTP）
        totp = pyotp.TOTP(get_user_secret(username))
        if totp.verify(otp):
            session['user'] = username
            return "Login successful"
    
    return "Login failed", 401
```

#### 2. 檢查弱口令

**弱密碼清單**：
```
❌ admin/123456
❌ admin/admin
❌ root/root
❌ password
❌ 123456
❌ qwerty
❌ 111111
```

**實施密碼策略**：
```python
import re

def check_password_strength(password):
    """
    密碼強度檢查
    """
    if len(password) < 12:
        return False, "密碼長度至少 12 個字元"
    
    if not re.search(r'[A-Z]', password):
        return False, "必須包含大寫字母"
    
    if not re.search(r'[a-z]', password):
        return False, "必須包含小寫字母"
    
    if not re.search(r'[0-9]', password):
        return False, "必須包含數字"
    
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        return False, "必須包含特殊字元"
    
    # 檢查常見弱密碼
    weak_passwords = ['password', '123456', 'admin', 'qwerty']
    if password.lower() in weak_passwords:
        return False, "密碼過於簡單"
    
    return True, "密碼強度合格"
```

#### 3. 限制或逐漸延遲失敗的登入嘗試

**實施速率限制**：

```python
from flask import Flask, request
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import time

app = Flask(__name__)

# 基於 IP 的速率限制
limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)

# 記錄失敗次數
failed_attempts = {}

@app.route('/login', methods=['POST'])
@limiter.limit("5 per minute")  # 每分鐘最多 5 次登入嘗試
def login():
    username = request.form['username']
    password = request.form['password']
    ip = get_remote_address()
    
    # 檢查失敗次數
    key = f"{ip}:{username}"
    if key in failed_attempts:
        attempts = failed_attempts[key]
        if attempts['count'] >= 5:
            # 延遲回應（指數退避）
            delay = min(2 ** (attempts['count'] - 5), 60)
            time.sleep(delay)
            return "Too many failed attempts", 429
    
    # 驗證密碼
    if verify_password(username, password):
        # 成功，清除失敗記錄
        if key in failed_attempts:
            del failed_attempts[key]
        return "Login successful"
    else:
        # 失敗，記錄
        if key not in failed_attempts:
            failed_attempts[key] = {'count': 0, 'first_attempt': time.time()}
        failed_attempts[key]['count'] += 1
        
        # 記錄所有失敗資訊並提醒管理員
        log_failed_login(ip, username)
        
        return "Login failed", 401
```

**日誌記錄與告警**：
```python
import logging

def log_failed_login(ip, username):
    """
    記錄失敗的登入嘗試
    """
    logger = logging.getLogger('security')
    logger.warning(f"Failed login attempt: IP={ip}, Username={username}")
    
    # 如果暴力破解或憑證填充被偵測到，提醒管理員
    if is_brute_force_attack(ip, username):
        send_alert_to_admin(f"Possible brute force attack from {ip}")
```

#### 4. 使用伺服器端安全的內置會話管理器

**Session ID 安全要求**：

```
✅ 登入後生成高度複雜的新隨機會話ID
✅ 會話ID不能在URL中
✅ 可以安全地存儲（HttpOnly Cookie）
✅ 登出時使其失效
✅ 絕對超時後使其失效
```

**實施範例（Express.js）**：

```javascript
const express = require('express');
const session = require('express-session');
const crypto = require('crypto');

const app = express();

// 設定安全的 Session
app.use(session({
    name: 'sessionId',  // 不使用預設名稱
    secret: process.env.SESSION_SECRET,  // 強密鑰
    resave: false,
    saveUninitialized: false,
    cookie: {
        httpOnly: true,      // 防止 XSS 竊取
        secure: true,        // 僅 HTTPS
        sameSite: 'strict',  // 防止 CSRF
        maxAge: 30 * 60 * 1000  // 30 分鐘超時
    },
    // 自訂 Session ID 生成
    genid: function(req) {
        return crypto.randomBytes(32).toString('hex');
    }
}));

// 登入後重新生成 Session ID
app.post('/login', (req, res) => {
    const { username, password } = req.body;
    
    if (verifyCredentials(username, password)) {
        // 重新生成 Session ID（防止 Session Fixation）
        req.session.regenerate((err) => {
            if (err) return res.status(500).send('Error');
            
            // 設定使用者資訊
            req.session.user = username;
            req.session.loginTime = Date.now();
            
            res.send('Login successful');
        });
    } else {
        res.status(401).send('Invalid credentials');
    }
});

// 登出時銷毀 Session
app.post('/logout', (req, res) => {
    req.session.destroy((err) => {
        if (err) return res.status(500).send('Error');
        res.clearCookie('sessionId');
        res.send('Logout successful');
    });
});

// 中介軟體：檢查 Session 超時
app.use((req, res, next) => {
    if (req.session.user) {
        const now = Date.now();
        const loginTime = req.session.loginTime || now;
        
        // 絕對超時：30 分鐘
        if (now - loginTime > 30 * 60 * 1000) {
            req.session.destroy();
            return res.status(401).send('Session expired');
        }
        
        // 更新最後活動時間（滾動超時）
        req.session.lastActivity = now;
    }
    next();
});
```

---

## 藍隊：偵測暴力破解攻擊

### SIEM 規則

```spl
# Splunk：偵測暴力破解攻擊
index=webapp sourcetype=auth_log action="login_failed"
| stats count by src_ip, username
| where count > 10
| eval threat_level="HIGH"
| eval attack_type="Brute Force"

# 偵測憑證填充攻擊（Credential Stuffing）
index=webapp sourcetype=auth_log action="login_failed"
| stats dc(username) as unique_users by src_ip
| where unique_users > 50
| eval threat_level="CRITICAL"
| eval attack_type="Credential Stuffing"
```

### Fail2Ban 配置

```ini
# /etc/fail2ban/jail.local
[webapp-login]
enabled = true
port = http,https
filter = webapp-login
logpath = /var/log/webapp/auth.log
maxretry = 5
bantime = 3600
findtime = 600
action = iptables-multiport[name=webapp, port="http,https", protocol=tcp]
```

---

**返回**: [📑 索引總表](../導覽索引.md) | [📘 主筆記](../資安維運與漏洞總筆記.md)
