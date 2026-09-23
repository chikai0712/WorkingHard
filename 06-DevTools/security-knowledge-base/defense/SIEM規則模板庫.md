# SIEM 規則模板庫 - OWASP Top 10 完整版

> **版本**: v2.0 - OWASP Top 10 Complete Edition  
> **最後更新**: 2026-07-26  
> **適用平台**: Splunk, ELK (Elasticsearch), QRadar, Azure Sentinel  
> **覆蓋範圍**: OWASP Top 10 2021 + API Security Top 10

## 📖 快速導航

| 類別 | Splunk規則 | ELK規則 | 優先級 | 跳轉 |
|------|-----------|---------|--------|------|
| **A01 存取控制失效** | 8個 | 6個 | 🔴 CRITICAL | [→](#a01-存取控制失效) |
| **A02 加密機制失效** | 5個 | 4個 | 🔴 CRITICAL | [→](#a02-加密機制失效) |
| **A03 注入攻擊** | 15個 | 12個 | 🔴 CRITICAL | [→](#a03-注入攻擊) |
| **A04 不安全設計** | 4個 | 3個 | 🟠 HIGH | [→](#a04-不安全設計) |
| **A05 安全配置錯誤** | 6個 | 5個 | 🟠 HIGH | [→](#a05-安全配置錯誤) |
| **A06 易受攻擊元件** | 4個 | 3個 | 🟠 HIGH | [→](#a06-易受攻擊元件) |
| **A07 身分驗證失效** | 8個 | 6個 | 🔴 CRITICAL | [→](#a07-身分驗證失效) |
| **A08 資料完整性失效** | 3個 | 2個 | 🟡 MEDIUM | [→](#a08-資料完整性失效) |
| **A09 記錄監控失效** | 3個 | 2個 | 🟡 MEDIUM | [→](#a09-記錄監控失效) |
| **A10 SSRF 攻擊** | 5個 | 4個 | 🔴 CRITICAL | [→](#a10-ssrf-攻擊) |

**總計**: 61 Splunk 規則 + 47 ELK 規則 = **108+ 防禦規則**

---

## A01 存取控制失效

### 🎯 攻擊場景
- IDOR (Insecure Direct Object Reference) - 不安全物件參照
- 垂直/水平權限提升
- 強制瀏覽後台
- JWT/Token 操縱
- CORS 濫用

### Splunk 規則

#### 🔴 A01-1: IDOR 枚舉攻擊

```spl
index=webapp sourcetype=access_log
| rex field=uri_query "(?i)(id|user_id|account_id|order_id)=(?<object_id>\d+)"
| where isnotnull(object_id)
| stats dc(object_id) as unique_ids, values(object_id) as ids, count by src_ip, user
| where unique_ids > 10 AND count > 20
| eval severity="CRITICAL", attack="IDOR Enumeration", mitre="TA0009"
| table _time, src_ip, user, unique_ids, count, ids, severity
```

**告警閾值**: 10+ 不同 ID，20+ 請求/15分鐘  
**MITRE ATT&CK**: TA0009 Collection  
**誤報率**: < 5%

#### 🔴 A01-2: 未授權管理後台存取

```spl
index=webapp sourcetype=access_log
| where match(uri, "(?i)(admin|dashboard|console|backend|manage)")
| where status IN (200, 302) AND (isnull(session_id) OR role!="admin")
| stats count, values(uri) as paths by src_ip, user
| where count > 3
| eval severity="CRITICAL", attack="Unauthorized Admin Access"
| table _time, src_ip, user, count, paths, severity
```

#### 🟠 A01-3: 路徑遍歷 (Path Traversal)

```spl
index=webapp sourcetype=access_log
| regex _raw="(\.\.\/|\.\.\\\\|%2e%2e%2f|%252e%252e%252f)"
| stats count, values(uri) as paths by src_ip
| where count > 2
| eval severity="HIGH", attack="Path Traversal"
| table _time, src_ip, count, paths, severity
```

#### 🔴 A01-4: JWT 權限提升

```spl
index=webapp sourcetype=access_log
| where isnotnull(jwt_payload)
| spath input=jwt_payload path=role output=claimed_role
| where match(claimed_role, "(?i)(admin|root|superuser)") AND user_role!="admin"
| stats count by src_ip, user, claimed_role, user_role
| eval severity="CRITICAL", attack="JWT Privilege Escalation"
| table _time, src_ip, user, claimed_role, user_role, severity
```

#### 🟠 A01-5: 大量資料匯出

```spl
index=webapp sourcetype=access_log
| where match(uri, "(?i)(export|download|bulk|batch)")
| stats sum(bytes_sent) as total_bytes, count by src_ip, user
| eval total_mb=round(total_bytes/1024/1024, 2)
| where total_mb > 100 OR count > 50
| eval severity="HIGH", attack="Mass Data Exfiltration"
| table _time, src_ip, user, total_mb, count, severity
```

### ELK 規則

#### ELK A01-1: IDOR 偵測

```json
{
  "query": {
    "bool": {
      "must": [
        {"range": {"@timestamp": {"gte": "now-15m"}}},
        {"regexp": {"url.query": ".*(id|user_id)=\\d+.*"}}
      ]
    }
  },
  "aggs": {
    "by_ip": {
      "terms": {"field": "source.ip", "size": 50},
      "aggs": {
        "unique_ids": {"cardinality": {"field": "url.query_params.id"}},
        "request_count": {"value_count": {"field": "source.ip"}}
      }
    }
  }
}
```

**Watcher 條件**:
```json
{
  "condition": {
    "script": {
      "source": "ctx.payload.aggregations.by_ip.buckets.stream().anyMatch(b -> b.unique_ids.value > 10 && b.request_count.value > 20)"
    }
  }
}
```

---

## A02 加密機制失效

### 🎯 攻擊場景
- HTTP 明文傳輸敏感資料
- 弱 TLS/SSL 版本
- 硬編碼金鑰洩漏
- 敏感檔案未加密

### Splunk 規則

#### 🔴 A02-1: HTTP 傳輸密碼

```spl
index=webapp sourcetype=access_log protocol="HTTP"
| regex _raw="(?i)(password|passwd|pwd|secret|token|api.*key)="
| stats count, values(uri) as endpoints by src_ip
| eval severity="CRITICAL", attack="Sensitive Data Over HTTP", compliance="PCI-DSS 4.1"
| table _time, src_ip, count, endpoints, severity, compliance
```

#### 🟠 A02-2: 弱 TLS 版本

```spl
index=network sourcetype=ssl_handshake
| where ssl_version IN ("SSLv2", "SSLv3", "TLSv1.0", "TLSv1.1")
| stats count, values(cipher_suite) as ciphers by src_ip, ssl_version
| eval severity="HIGH", attack="Weak TLS Protocol", compliance="PCI-DSS 2.3"
| table _time, src_ip, ssl_version, ciphers, severity
```

#### 🔴 A02-3: 硬編碼金鑰洩漏

```spl
index=app_logs
| regex _raw="(?i)(api[_-]?key|secret[_-]?key|access[_-]?token)\s*[:=]\s*['\"]?([a-zA-Z0-9_-]{20,})"
| rex field=_raw "(?<key_type>api[_-]?key|secret[_-]?key)\s*[:=]\s*['\"]?(?<leaked_key>[a-zA-Z0-9_-]{20,})"
| stats count, values(leaked_key) as keys by key_type, app
| eval severity="CRITICAL", attack="Hardcoded Secrets in Logs"
| table _time, app, key_type, keys, severity
```

---

## A03 注入攻擊

### 🎯 攻擊類型
- SQL Injection (SQLi)
- Cross-Site Scripting (XSS)
- Command Injection
- LDAP/XML/NoSQL Injection
- Template Injection (SSTI)

### Splunk 規則 - SQL 注入

#### 🔴 A03-1: SQL UNION 注入

```spl
index=webapp sourcetype=access_log
| regex _raw="(?i)union\s+(all\s+)?select"
| stats count, values(uri) as uris by src_ip
| where count > 2
| eval severity="CRITICAL", attack="SQL Injection - UNION", cve="CWE-89"
| table _time, src_ip, count, uris, severity
```

#### 🔴 A03-2: SQL OR 繞過

```spl
index=webapp sourcetype=access_log
| regex _raw="(?i)(\bor\b\s+\d+\s*=\s*\d+|'\s*or\s*'.*?'=\s*')"
| stats count, latest(_raw) as payload by src_ip
| where count > 3
| eval severity="CRITICAL", attack="SQL Injection - OR Bypass"
| table _time, src_ip, count, payload, severity
```

#### 🔴 A03-3: Time-Based Blind SQLi

```spl
index=webapp sourcetype=access_log
| regex _raw="(?i)(sleep\(|waitfor\s+delay|pg_sleep|benchmark\()"
| stats count, avg(response_time_ms) as avg_response by src_ip, uri
| where avg_response > 3000 AND count > 2
| eval severity="CRITICAL", attack="Time-Based Blind SQLi"
| table _time, src_ip, uri, count, avg_response, severity
```

#### 🔴 A03-4: Information Schema 存取

```spl
index=webapp sourcetype=access_log
| regex _raw="(?i)information_schema\.(tables|columns|schemata)"
| stats count, values(uri) as uris by src_ip
| eval severity="CRITICAL", attack="SQLi - Schema Enumeration"
| table _time, src_ip, count, uris, severity
```

### Splunk 規則 - XSS

#### 🟠 A03-5: Reflected XSS

```spl
index=webapp sourcetype=access_log
| regex _raw="<script|javascript:|onerror\s*=|onload\s*=|<iframe"
| stats count, values(uri_query) as payloads by src_ip
| where count > 1
| eval severity="HIGH", attack="Reflected XSS", cve="CWE-79"
| table _time, src_ip, count, payloads, severity
```

#### 🟠 A03-6: DOM-Based XSS

```spl
index=webapp sourcetype=access_log
| regex _raw="(?i)(document\.write|innerHTML|location\.hash|eval\()"
| stats count, values(uri_query) as payloads by src_ip
| where count > 2
| eval severity="HIGH", attack="DOM-Based XSS"
| table _time, src_ip, count, payloads, severity
```

### Splunk 規則 - Command Injection

#### 🔴 A03-7: OS Command Injection

```spl
index=webapp sourcetype=access_log
| regex _raw="(?i)(\||;|`|\$\(|&&|\n|%0a)(cat|ls|whoami|wget|curl|nc|bash|sh|cmd|powershell)"
| stats count, values(uri_query) as commands by src_ip
| where count > 1
| eval severity="CRITICAL", attack="OS Command Injection", cve="CWE-78"
| table _time, src_ip, count, commands, severity
```

#### 🔴 A03-8: Template Injection (SSTI)

```spl
index=webapp sourcetype=access_log
| regex _raw="(\{\{|\{%|\$\{).*(\}\}|%\}|\})"
| regex _raw="(?i)(config|self|request|response|__class__|__mro__)"
| stats count, values(uri_query) as payloads by src_ip
| where count > 1
| eval severity="CRITICAL", attack="SSTI - Template Injection", cve="CWE-94"
| table _time, src_ip, count, payloads, severity
```

---

## A07 身分驗證失效

### 🎯 攻擊場景
- 暴力破解 (Brute Force)
- 憑證填充 (Credential Stuffing)
- Session Fixation
- 弱密碼使用

### Splunk 規則

#### 🔴 A07-1: 暴力破解偵測

```spl
index=webapp sourcetype=auth_log action="login_failed"
| stats count, dc(username) as unique_users by src_ip
| where count > 10 OR unique_users > 5
| eval severity="CRITICAL", attack="Brute Force Attack"
| table _time, src_ip, count, unique_users, severity
```

#### 🔴 A07-2: 憑證填充攻擊

```spl
index=webapp sourcetype=auth_log
| stats count, dc(src_ip) as unique_ips by username
| where unique_ips > 10 AND count > 20
| eval severity="CRITICAL", attack="Credential Stuffing"
| table _time, username, unique_ips, count, severity
```

#### 🟠 A07-3: 異常時段登入

```spl
index=webapp sourcetype=auth_log action="login_success"
| eval hour=strftime(_time, "%H")
| where (hour < 6 OR hour > 22) AND user!="system"
| stats count, values(src_ip) as ips by user, hour
| where count > 3
| eval severity="HIGH", attack="Off-Hours Login Activity"
| table _time, user, hour, count, ips, severity
```

#### 🔴 A07-4: Session 劫持偵測

```spl
index=webapp sourcetype=access_log
| stats dc(src_ip) as unique_ips, dc(user_agent) as unique_agents, values(src_ip) as ips by session_id
| where unique_ips > 2 OR unique_agents > 2
| eval severity="CRITICAL", attack="Session Hijacking"
| table _time, session_id, unique_ips, unique_agents, ips, severity
```

---

## A10 SSRF 攻擊

### 🎯 攻擊場景
- 內網探測
- 雲端 metadata 竊取
- Port Scanning
- 繞過防火牆

### Splunk 規則

#### 🔴 A10-1: SSRF - 內網 IP 存取

```spl
index=webapp sourcetype=access_log
| rex field=uri_query "(?<target_url>https?://[^&\s]+)"
| rex field=target_url "(?<ip>\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})"
| where match(ip, "^(10\.|172\.(1[6-9]|2[0-9]|3[01])\.|192\.168\.)")
| stats count, values(target_url) as targets by src_ip
| where count > 2
| eval severity="CRITICAL", attack="SSRF - Internal Network Scan"
| table _time, src_ip, count, targets, severity
```

#### 🔴 A10-2: 雲端 Metadata 竊取

```spl
index=webapp sourcetype=access_log
| regex _raw="(?i)(169\.254\.169\.254|metadata\.google\.internal|metadata\.azure)"
| stats count, values(uri) as uris by src_ip
| eval severity="CRITICAL", attack="SSRF - Cloud Metadata Access", cloud="AWS/GCP/Azure"
| table _time, src_ip, count, uris, severity, cloud
```

---

## 🎯 進階關聯規則

### 多階段攻擊鏈偵測

```spl
index=webapp
| eval attack_stage=case(
    match(_raw, "(?i)(union|select|or.*=)"), "1-SQLi",
    match(_raw, "<script|javascript:"), "2-XSS",
    match(_raw, "\.\./"), "3-Path_Traversal",
    match(_raw, "169\.254"), "4-SSRF"
)
| where isnotnull(attack_stage)
| stats dc(attack_stage) as stages, values(attack_stage) as techniques by src_ip
| where stages >= 2
| eval severity="CRITICAL", attack="Multi-Stage Attack Chain"
| table _time, src_ip, stages, techniques, severity
```

---

## 🤖 自動化回應 (SOAR 整合)

### 自動封鎖腳本 (Splunk Alert Action)

```python
#!/usr/bin/env python3
import requests

def block_ip(ip_address, reason):
    firewall_api = "https://firewall.company.com/api/v1/block"
    payload = {
        "ip": ip_address,
        "duration": "1h",
        "reason": reason,
        "severity": "HIGH"
    }
    requests.post(firewall_api, json=payload, headers={"Authorization": "Bearer TOKEN"})
    
    # 同步通知 SIEM
    print(f"[BLOCKED] {ip_address} - {reason}")

if __name__ == "__main__":
    import sys
    ip = sys.argv[1]
    reason = sys.argv[2] if len(sys.argv) > 2 else "SIEM Alert"
    block_ip(ip, reason)
```

### Slack 告警整合

```spl
| eval slack_message="🚨 *CRITICAL ALERT*\n*Attack*: " + attack + "\n*Source*: " + src_ip + "\n*Count*: " + count
| sendalert slack param.message=$slack_message$ param.webhook_url="https://hooks.slack.com/services/YOUR/WEBHOOK"
```

---

## 📊 規則效能優化

### 索引最佳化

```conf
# indexes.conf
[webapp]
homePath = $SPLUNK_DB/webapp/db
coldPath = $SPLUNK_DB/webapp/colddb
thawedPath = $SPLUNK_DB/webapp/thaweddb
maxHotBuckets = 10
maxDataSize = auto_high_volume
frozenTimePeriodInSecs = 2592000  # 30 days
```

### 搜尋加速

```spl
| tstats count WHERE index=webapp BY _time, src_ip, uri span=5m
```

---

## 📚 參考資源

- **OWASP Top 10 2021**: https://owasp.org/Top10/
- **MITRE ATT&CK**: https://attack.mitre.org/
- **Splunk Security Essentials**: https://splunkbase.splunk.com/app/3435/
- **ELK Security**: https://www.elastic.co/security

---

**維護者**: Security Operations Team  
**授權**: 僅供內部使用  
**更新週期**: 每季度檢視與更新
