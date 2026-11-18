# 搬到 Windows：安裝與搬移步驟

搬完以後，整套系統（網頁、爬蟲、新聞、技術分析、AI 評審、群益即時報價）都在 Windows 一台跑，資料也只有一份。

> 搬完後 Mac 就不要再啟動系統，不然兩台會各抓一次資料、各推一次 Telegram。

## 1. 安裝基本工具（PowerShell，一次就好）

```powershell
winget install Git.Git
winget install Python.Python.3.12
winget install OpenJS.NodeJS.LTS
```

裝完後**關掉 PowerShell 再重開一個**，再確認版本：

```powershell
git --version; py -3.12 --version; node -v; npm -v
```

## 2. 安裝三個 AI CLI 並登入（用訂閱額度，不用 API key）

| 成員 | 安裝 | 登入／測試 |
|---|---|---|
| Claude | `irm https://claude.ai/install.ps1 \| iex` | 執行 `claude`，照畫面登入後輸入 `/exit` |
| Codex | `npm install -g @openai/codex` | `codex login` |
| Gemini（Antigravity CLI） | `irm https://antigravity.google/cli/install.ps1 \| iex` | 執行 `agy`，照畫面登入 |

每裝完一個都要重開 PowerShell，指令才找得到。

## 3. 更新程式

```powershell
cd C:\Projects\Stock_Analize
git status          # 確認沒有自己改過、還沒存的檔案
git pull
```

## 4. 設定檔 backend\.env

Windows 原本的 `backend\.env` 已經有群益帳密，**保留不要覆蓋**，再補上：

- Mac 上 `backend/.env` 裡的 `TELEGRAM_BOT_TOKEN`、`TELEGRAM_CHAT_ID` 兩行，複製貼過來
- AI 評審團的設定不用自己填，第一次一鍵啟動時會自動加進去

## 5. 搬資料（選擇性）

就算不搬，價格、大盤籌碼（約 30 天）、新聞也都會重新抓。只有**自選股清單**和**過去的 AI 判斷紀錄**是 Mac 獨有的，想保留才需要搬。

在 Mac（終端機）：

```bash
cd ~/Desktop/Project/WorkingHard/03-Data-Analytics/Stock_Analize/backend
.venv/bin/python scripts/export_db.py
```

會產生 `backend/stock_data_export.db`，用隨身碟、雲端硬碟或 LINE 傳到 Windows。

在 Windows：**先確定系統沒有在跑**，把舊的 `backend\stock_data.db` 改名成 `stock_data.old.db` 備份起來，再把傳過來的檔案改名成 `stock_data.db`，放進 `C:\Projects\Stock_Analize\backend\`。

## 6. 啟動

點兩下 `C:\Projects\Stock_Analize\一鍵啟動.bat`。

- 第一次會安裝套件，需要幾分鐘
- 完成後會自動開瀏覽器到 http://localhost:5173/ai
- 系統狀態：http://localhost:5173/system ，包含群益在內，每個功能都有自己的燈號
- 要停止：關掉黑色視窗，或點 `一鍵停止.bat`

> 群益已經包含在一鍵啟動裡，**不要再另外開 `啟動群益監控.bat`**，不然會重複登入。

## 7. 檢查 AI 三個成員

```powershell
cd C:\Projects\Stock_Analize\backend
.venv\Scripts\python.exe scripts\check_ai_cli.py --long
```

三個都顯示 ✓ 就代表長提示也送得進去。

在 Windows 上，提示詞是從標準輸入（stdin）送進 CLI 的，因為 Windows 命令列有長度限制。如果某個 CLI 不支援這種送法，可以在 `backend\.env` 裡自訂它的指令，例如：

```
GEMINI_CLI_CMD=agy -p {prompt} --sandbox --output-format text
```

## 常見問題

- **port 8000 被占用**：通常是舊的 futures-dashboard 還開著，關掉它的視窗再重新啟動。
- **某個功能一直重啟**：看 `logs\<功能>.out`（例如 `logs\news.out`），把最後幾行貼給 Claude。
- **群益燈號紅色**：先執行 `.venv\Scripts\python.exe -m workers.capital check`。期貨報價權限要等群益開通。
