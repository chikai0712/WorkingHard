# Codebase-Memory-MCP - 程式碼庫記憶系統

> **最後更新**: 2026-07-30  
> **專案類型**: MCP Server / AI 輔助開發工具  
> **技術**: Model Context Protocol (MCP)  
> **應用場景**: 程式碼庫記憶、AI 開發助手

**[📑 返回主筆記](../資安維運與漏洞總筆記.md)**

---

## 📖 目錄

- [專案簡介](#專案簡介)
- [MCP 協議介紹](#mcp-協議介紹)
- [核心功能](#核心功能)
- [技術架構](#技術架構)
- [使用場景](#使用場景)
- [安裝與設定](#安裝與設定)
- [實戰應用](#實戰應用)
- [資安考量](#資安考量)
- [與其他工具整合](#與其他工具整合)

---

## 🎯 專案簡介

**Codebase-Memory-MCP** 是一個基於 **Model Context Protocol (MCP)** 的程式碼庫記憶系統，旨在為 AI 助手提供持久化的程式碼庫理解能力。

### 核心定位

- **程式碼庫索引**: 自動分析和索引程式碼結構
- **語意記憶**: 建立程式碼的語意理解和關聯
- **AI 整合**: 透過 MCP 協議與 AI 助手（如 Claude、GPT）整合
- **持久化上下文**: 跨對話保持程式碼庫理解

### 解決的問題

傳統 AI 助手的限制：
- ❌ 每次對話都需要重新理解程式碼庫
- ❌ 無法記住之前的分析結果
- ❌ 對大型程式碼庫的理解不完整
- ❌ 缺乏程式碼間的語意關聯

Codebase-Memory-MCP 的解決方案：
- ✅ 一次索引，長期使用
- ✅ 持久化記憶程式碼結構
- ✅ 智能分塊處理大型專案
- ✅ 建立程式碼語意圖譜

---

## 🔌 MCP 協議介紹

### 什麼是 MCP？

**Model Context Protocol (MCP)** 是 Anthropic 提出的開放協議，用於：
- 標準化 AI 模型與外部工具的通訊
- 提供結構化的上下文管理
- 支援多種資料源整合

### MCP 的優勢

```
傳統方式:
AI 助手 → 每次都要重新讀取所有程式碼 → 效率低

使用 MCP:
AI 助手 → MCP Server（已索引的程式碼庫）→ 快速查詢 → 高效回應
```

### MCP Server 的作用

- **資料抽象層**: 將程式碼庫轉換為 AI 可理解的格式
- **快取機制**: 避免重複分析
- **查詢介面**: 提供語意搜尋和結構化查詢
- **權限管理**: 控制 AI 可存取的程式碼範圍

---

## ⚡ 核心功能

### 1. 程式碼庫索引

```python
# 自動分析程式碼結構
features:
  - 檔案樹狀結構
  - 函數/類別定義
  - 依賴關係圖
  - 文檔註解提取
  - 程式碼複雜度分析
```

**支援的語言:**
- Python
- JavaScript/TypeScript
- Java
- Go
- Rust
- C/C++
- 更多...

### 2. 語意搜尋

```
使用者查詢: "找出處理用戶認證的程式碼"

系統回應:
1. auth/login.py - handle_login() [相關度: 95%]
2. middleware/auth.py - verify_token() [相關度: 87%]
3. models/user.py - authenticate() [相關度: 82%]
```

### 3. 程式碼關聯

建立程式碼間的關聯圖譜：
- **調用關係**: 函數 A 調用函數 B
- **繼承關係**: 類別 X 繼承類別 Y
- **依賴關係**: 模組 M1 依賴模組 M2
- **資料流向**: 變數在不同函數間的傳遞

### 4. 持久化記憶

```
第一次對話:
使用者: "這個專案的架構是什麼？"
AI: [分析並索引整個程式碼庫，建立記憶]

第二次對話（數天後）:
使用者: "之前討論的登入模組在哪？"
AI: [從記憶中直接查詢，無需重新分析]
```

---

## 🏗️ 技術架構

### 系統組成

```
┌─────────────────────────────────────────┐
│         AI 助手 (Claude/GPT)            │
│  • 程式碼理解                            │
│  • 問答系統                              │
│  • 建議生成                              │
└──────────────┬──────────────────────────┘
               │ MCP Protocol
┌──────────────▼──────────────────────────┐
│     Codebase-Memory-MCP Server          │
│  • 索引引擎                              │
│  • 語意分析                              │
│  • 快取管理                              │
│  • 查詢處理                              │
└──────────────┬──────────────────────────┘
               │
┌──────────────▼──────────────────────────┐
│         向量資料庫 / 存儲層              │
│  • 程式碼嵌入向量                        │
│  • 結構化索引                            │
│  • 關聯圖譜                              │
└──────────────┬──────────────────────────┘
               │
┌──────────────▼──────────────────────────┐
│            程式碼庫                      │
│  • Git 倉庫                             │
│  • 本地專案                              │
└─────────────────────────────────────────┘
```

### 資料流程

1. **索引階段**
   ```
   程式碼庫 → AST 解析 → 語意提取 → 向量化 → 存儲
   ```

2. **查詢階段**
   ```
   使用者問題 → 語意理解 → 向量搜尋 → 結果排序 → AI 回應
   ```

---

## 🎯 使用場景

### 場景 1: 快速理解新專案

```
開發者接手一個大型專案（10萬行程式碼）

傳統方式:
- 花費數週閱讀程式碼
- 手動追蹤函數調用
- 記筆記整理架構

使用 Codebase-Memory-MCP:
1. 啟動索引（15 分鐘）
2. 詢問 AI:
   - "這個專案的主要模組是什麼？"
   - "用戶登入流程是如何實現的？"
   - "哪些函數處理支付邏輯？"
3. 快速建立全局理解
```

### 場景 2: Bug 追蹤與修復

```
使用者: "為什麼用戶無法登出？"

AI (使用 MCP):
1. 查詢登出相關程式碼
2. 分析調用鏈路
3. 發現問題: logout() 函數缺少 session.clear()
4. 提供修復建議與程式碼
```

### 場景 3: 重構規劃

```
使用者: "我想重構認證模組，影響範圍有多大？"

AI (使用 MCP):
1. 分析認證模組的所有調用者
2. 列出受影響的文件和函數
3. 評估重構風險
4. 提供遷移步驟建議
```

### 場景 4: 資安審查

```
使用者: "找出所有使用 SQL 查詢的地方"

AI (使用 MCP):
1. 搜尋包含 SQL 操作的程式碼
2. 檢測是否使用參數化查詢
3. 標記潛在的 SQL 注入風險
4. 提供修復建議

範例輸出:
⚠️ 高風險（5 處）:
  - api/users.py:45 - 直接字串拼接
  - views/search.py:123 - 未過濾使用者輸入
  
✅ 安全（23 處）:
  - models/product.py:67 - 使用 ORM
  - api/orders.py:89 - 參數化查詢
```

### 場景 5: API 文檔生成

```
使用者: "生成所有 REST API 端點的文檔"

AI (使用 MCP):
1. 掃描所有路由定義
2. 提取參數和回傳值
3. 彙整文檔註解
4. 生成 OpenAPI/Swagger 規範
```

---

## 🚀 安裝與設定

### 系統要求

- **Node.js**: 18+ 或 Python 3.9+（取決於實作語言）
- **記憶體**: 至少 4GB RAM
- **磁碟空間**: 依程式碼庫大小而定（通常為程式碼庫的 2-3 倍）
- **向量資料庫**: ChromaDB / Qdrant / Pinecone（可選）

### 安裝步驟

#### 方法 1: 使用 npm（如果是 Node.js 版本）

```bash
# 全局安裝
npm install -g codebase-memory-mcp

# 或本地安裝
npm install codebase-memory-mcp
```

#### 方法 2: 使用 pip（如果是 Python 版本）

```bash
pip install codebase-memory-mcp
```

#### 方法 3: 從源碼安裝

```bash
# 克隆倉庫
git clone https://github.com/[username]/codebase-memory-mcp.git
cd codebase-memory-mcp

# 安裝依賴
npm install  # 或 pip install -r requirements.txt

# 建構
npm run build  # 或 python setup.py install
```

### 基礎配置

```yaml
# config.yaml
server:
  host: "localhost"
  port: 3000
  
codebase:
  path: "/path/to/your/project"
  exclude:
    - "node_modules"
    - ".git"
    - "dist"
    - "build"
  include_extensions:
    - ".py"
    - ".js"
    - ".ts"
    - ".java"
    - ".go"

indexing:
  chunk_size: 512        # 程式碼塊大小（tokens）
  overlap: 50            # 重疊部分
  batch_size: 100        # 批次處理大小
  
embedding:
  model: "text-embedding-3-small"  # OpenAI
  # 或 "sentence-transformers/all-MiniLM-L6-v2"  # 本地模型
  
storage:
  type: "chromadb"       # 或 "qdrant", "pinecone"
  path: "./codebase-memory-data"
  
security:
  enable_auth: true
  api_key: "your-secret-key"
  allowed_ips:
    - "127.0.0.1"
```

### 與 AI 助手整合

#### Claude Desktop 整合

```json
// ~/Library/Application Support/Claude/claude_desktop_config.json
{
  "mcpServers": {
    "codebase-memory": {
      "command": "node",
      "args": ["/path/to/codebase-memory-mcp/dist/index.js"],
      "env": {
        "CODEBASE_PATH": "/path/to/your/project"
      }
    }
  }
}
```

---

## 💡 實戰應用

### 應用 1: 初始化程式碼庫

```bash
# 對專案進行索引
codebase-memory index --path /path/to/project

# 輸出範例:
📊 索引統計:
  • 檔案總數: 1,234
  • 程式碼行數: 89,567
  • 函數/方法: 3,456
  • 類別: 789
  • 索引時間: 15.3 分鐘
  • 存儲大小: 245 MB

✅ 索引完成！現在可以開始查詢。
```

### 應用 2: 互動式查詢

```bash
# 啟動互動模式
codebase-memory query

> 找出所有的 API 端點
📍 找到 47 個 API 端點:
  • GET  /api/users
  • POST /api/users
  • GET  /api/users/:id
  ...

> 顯示用戶認證流程
🔍 用戶認證流程:
  1. client → POST /api/auth/login
  2. AuthController.login() → UserService.authenticate()
  3. UserService.authenticate() → Database.query()
  4. 生成 JWT Token → 返回客戶端
  
  相關文件:
  - api/auth.js:23-45
  - services/user.js:89-120
  - middleware/jwt.js:12-34
```

### 應用 3: 程式碼搜尋

```bash
# 語意搜尋
codebase-memory search "處理檔案上傳"

# 結果:
🎯 相關程度排序:
  1. [96%] api/upload.js:handleFileUpload() 
     "處理多檔案上傳，支援圖片和文件"
  
  2. [84%] middleware/multer.js:fileFilter()
     "檔案類型過濾和大小限制"
  
  3. [78%] utils/storage.js:saveToS3()
     "上傳檔案到 S3 儲存"
```

---

## 🔒 資安考量

### 1. 敏感資料保護

⚠️ **風險**: 程式碼中可能包含敏感資訊
- API Keys
- 資料庫密碼
- 加密金鑰
- 商業邏輯

**防護措施:**

```yaml
# 配置敏感資料過濾
security:
  filter_patterns:
    - "password\\s*=\\s*['\"].*['\"]"
    - "api_key\\s*=\\s*['\"].*['\"]"
    - "secret\\s*=\\s*['\"].*['\"]"
  
  redact_files:
    - ".env"
    - "config/secrets.yaml"
    - "credentials.json"
```

### 2. 存取控制

```yaml
# 設定存取權限
access_control:
  require_auth: true
  api_key_header: "X-API-Key"
  
  rate_limiting:
    max_requests: 100
    window: "1m"
  
  ip_whitelist:
    - "192.168.1.0/24"
    - "10.0.0.0/8"
```

### 3. 資料加密

```python
# 儲存時加密
from cryptography.fernet import Fernet

# 加密程式碼片段
def encrypt_code_snippet(code: str, key: bytes) -> bytes:
    f = Fernet(key)
    return f.encrypt(code.encode())

# 解密時查詢
def decrypt_for_query(encrypted: bytes, key: bytes) -> str:
    f = Fernet(key)
    return f.decrypt(encrypted).decode()
```

### 4. 審計日誌

```python
# 記錄所有查詢
audit_log = {
    "timestamp": "2026-07-30T10:23:45Z",
    "user": "developer@company.com",
    "query": "find authentication code",
    "results_count": 15,
    "ip_address": "192.168.1.100"
}
```

---

## 🔄 與其他工具整合

### 與 IDE 整合

#### VS Code 擴展

```json
// settings.json
{
  "codebaseMemory.enabled": true,
  "codebaseMemory.serverUrl": "http://localhost:3000",
  "codebaseMemory.autoIndex": true
}
```

### 與 CI/CD 整合

```yaml
# .github/workflows/codebase-index.yml
name: Update Codebase Memory

on:
  push:
    branches: [ main ]

jobs:
  index:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Install Codebase Memory
        run: npm install -g codebase-memory-mcp
      
      - name: Update Index
        run: codebase-memory index --path . --incremental
      
      - name: Upload Index
        run: codebase-memory upload --remote ${{ secrets.MCP_SERVER_URL }}
```

### 與其他 MCP 工具整合

可以與以下工具配合使用：
- **HexStrike MCP**: AI 自主攻防 - [查看指南](./AI自主攻防架構-HexStrike-MCP完整指南.md)
- **Filesystem MCP**: 檔案系統操作
- **Git MCP**: Git 倉庫管理
- **Database MCP**: 資料庫查詢

---

## 📊 效能優化

### 1. 增量索引

```bash
# 只索引變更的檔案
codebase-memory index --incremental

# 指定 Git commit 範圍
codebase-memory index --since HEAD~10
```

### 2. 快取策略

```yaml
cache:
  enabled: true
  ttl: 3600  # 1 小時
  max_size: "2GB"
  strategy: "LRU"  # 最近最少使用
```

### 3. 並行處理

```yaml
performance:
  parallel_workers: 4
  chunk_processing: "async"
  batch_embedding: true
```

---

## 📚 參考資源

### 官方資源

- **GitHub**: https://github.com/[username]/codebase-memory-mcp
- **MCP 協議**: https://modelcontextprotocol.io/
- **Anthropic MCP**: https://docs.anthropic.com/claude/docs/mcp

### 相關工具

- **HexStrike MCP**: [AI 自主攻防架構](./AI自主攻防架構-HexStrike-MCP完整指南.md)
- **Strix**: [AI 滲透測試工具](./Strix-AI滲透測試工具.md)
- **free-for-dev**: [開發者免費資源](./free-for-dev-開發者免費資源.md)

### 學習資源

1. **MCP 協議深入理解**
2. **向量資料庫應用**
3. **程式碼語意分析**
4. **AI 輔助開發工具鏈**

---

## 🎯 總結

**Codebase-Memory-MCP** 是一個強大的工具，能夠：

✅ **提升開發效率** - 快速理解大型程式碼庫  
✅ **知識持久化** - 跨對話保持程式碼理解  
✅ **語意搜尋** - 自然語言查詢程式碼  
✅ **AI 增強** - 與現代 AI 助手無縫整合  
✅ **資安輔助** - 協助程式碼安全審查  

**適用場景:**
- 🔍 程式碼庫探索與理解
- 🐛 Bug 追蹤與修復
- 🔄 程式碼重構規劃
- 🔒 安全審查與漏洞掃描
- 📖 自動文檔生成

**建議:**
- 對重要專案建立索引
- 定期更新程式碼庫記憶
- 注意敏感資料保護
- 與團隊共享索引結果

---

**[📑 返回主筆記](../資安維運與漏洞總筆記.md)** | **[🤖 HexStrike MCP](./AI自主攻防架構-HexStrike-MCP完整指南.md)** | **[🤖 Strix AI](./Strix-AI滲透測試工具.md)**
