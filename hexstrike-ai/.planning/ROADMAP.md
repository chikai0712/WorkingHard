# HexStrike AI — 安裝與整合路線圖

## 專案階段規劃

### Phase 0: 環境準備 ✅
- [x] 下載專案原始碼
- [x] 分析專案結構與依賴
- [x] 檢查系統 Python 版本
- [x] 找到可用的 Python 3.14.6

### Phase 1: 基礎安裝 ✅
- [x] 建立 Python 虛擬環境 (Python 3.14.6)
- [x] 安裝核心 Python 依賴套件
  - [x] flask, requests, psutil, fastmcp
  - [x] beautifulsoup4, selenium, webdriver-manager
  - [x] aiohttp, mitmproxy
  - [x] pwntools, angr, bcrypt
- [x] 處理依賴衝突（unicorn 需 cmake，暫時跳過）
- [x] 驗證伺服器可啟動

### Phase 2: MCP 整合設定 ⏳
- [ ] 定位 Cursor MCP 設定檔
- [ ] 配置 hexstrike-ai MCP server
- [ ] 設定伺服器路徑與參數
- [ ] 測試 Cursor 連線
- [ ] 驗證 MCP 通訊

**設定範例**：
```json
{
  "mcpServers": {
    "hexstrike-ai": {
      "command": "python3",
      "args": [
        "/Users/ckchiu/Desktop/Project/hexstrike-ai/hexstrike_mcp.py",
        "--server",
        "http://localhost:8888"
      ],
      "description": "HexStrike AI v6.0 - 150+ Security Tools Automation",
      "timeout": 300,
      "disabled": false,
      "alwaysAllow": []
    }
  }
}
```

### Phase 3: 啟動與測試 📋
- [ ] 啟動 hexstrike_server.py 背景服務
- [ ] 驗證健康檢查端點
- [ ] 測試基本 API 呼叫
- [ ] 從 Cursor 測試 MCP 連線
- [ ] 執行簡單測試指令

**驗證指令**：
```bash
# 1. 啟動伺服器（背景執行）
cd /Users/ckchiu/Desktop/Project/hexstrike-ai
source hexstrike-env/bin/activate
nohup python hexstrike_server.py > hexstrike.log 2>&1 &

# 2. 健康檢查
curl http://localhost:8888/health

# 3. 測試簡單指令
curl -X POST http://localhost:8888/api/command \
  -H "Content-Type: application/json" \
  -d '{"command": "whoami"}'
```

### Phase 4: 安全工具安裝（選配）📋
根據使用需求安裝外部工具：

#### 4a. 網路掃描工具
- [ ] nmap
- [ ] masscan
- [ ] rustscan
- [ ] amass
- [ ] subfinder

#### 4b. Web 應用工具
- [ ] gobuster
- [ ] feroxbuster
- [ ] nuclei
- [ ] sqlmap
- [ ] nikto

#### 4c. 密碼工具
- [ ] john
- [ ] hashcat
- [ ] hydra

#### 4d. 二進位分析
- [ ] gdb + pwndbg/peda
- [ ] radare2
- [ ] ghidra
- [ ] binwalk

#### 4e. 雲端安全
- [ ] prowler
- [ ] trivy
- [ ] kube-hunter

**Homebrew 快速安裝（macOS）**：
```bash
brew install nmap masscan gobuster feroxbuster \
             john hydra hashcat sqlmap nikto \
             radare2 binwalk
```

**Kali Linux 推薦**：大部分工具預裝

### Phase 5: 進階配置（選配）📋
- [ ] 配置 Browser Agent（Chrome/Chromium）
- [ ] 安裝 unicorn（需 cmake）
- [ ] 配置雲端工具 API Keys
- [ ] 設定 OSINT 工具 API Keys
- [ ] 建立測試環境（Docker/VM）

### Phase 6: 文件與最佳實踐 📋
- [ ] 建立使用範例文件
- [ ] 撰寫常用工作流程
- [ ] 設定日誌管理
- [ ] 建立備份策略
- [ ] 設定權限控管

## 目前狀態追蹤

| 階段 | 狀態 | 完成度 | 阻礙 |
|------|------|--------|------|
| Phase 0 | ✅ Complete | 100% | 無 |
| Phase 1 | ✅ Complete | 95% | unicorn 需 cmake |
| Phase 2 | ⏳ In Progress | 30% | 需定位 Cursor 設定檔 |
| Phase 3 | 📋 Pending | 0% | 等待 Phase 2 |
| Phase 4 | 📋 Optional | 0% | 按需安裝 |
| Phase 5 | 📋 Optional | 0% | 按需配置 |
| Phase 6 | 📋 Optional | 0% | 按需建立 |

## Next Steps

### 立即行動（Phase 2）
1. **確認 Cursor MCP 設定位置**
   - 檢查 `~/.cursor-mcp/config.json`
   - 或 VS Code 設定檔 `.vscode/settings.json`

2. **配置 MCP Server**
   - 使用上方 JSON 範例
   - 修改路徑為實際路徑
   - 重啟 Cursor

3. **測試連線**
   - 在 Cursor 中測試 MCP 工具呼叫
   - 驗證回應正常

### 可選後續（Phase 4+）
- 根據實際使用需求安裝外部工具
- 優先安裝最常用的工具（nmap、gobuster、nuclei）
- 逐步擴充工具庫

## 風險與注意事項

### 高風險警告 ⚠️
- **此工具提供 AI 直接執行滲透測試命令的能力**
- **必須在隔離環境使用**
- **僅用於已授權的測試**

### 技術風險
- Python 3.14 屬於較新版本，部分套件可能相容性問題
- unicorn 未安裝會影響 pwntools 部分功能
- 外部工具未安裝時，對應功能無法使用

### 緩解措施
- 定期更新依賴套件
- 監控錯誤日誌
- 建立測試環境進行驗證
- 遵守法律與授權範圍

## 參考資源

- **官方 GitHub**: https://github.com/0x4m4/hexstrike-ai
- **安裝影片**: https://www.youtube.com/watch?v=pSoftCagCm8
- **官方網站**: https://www.hexstrike.com
- **FastMCP 文件**: https://github.com/jlowin/fastmcp
- **MCP Protocol**: https://modelcontextprotocol.io
