# 🖥️ AI 條條通 — Windows 一鍵部署與開機自動作業指南

> 專案內所有 `npm run ...` 指令皆已透過 `scripts/run.mjs` 全面改寫為 **Windows / macOS 雙平台原生適用**，並內建兩支一鍵雙擊 `.bat` 腳本，完全不需要背複雜指令！

---

## 🚀 三步驟完成搬家（約 5 分鐘）

### 步驟 1：把專案放上 Windows 電腦（並複製 4 個私密憑證檔）
1. 將專案資料夾複製到 Windows 電腦，**保持 `Project\07-Personal\ai-video-studio` 的層級**（例如 `D:\Project\07-Personal\ai-video-studio`）。
   - 用 Git：在 Mac 專案內執行 `git bundle create ~/ai-video-studio.bundle --all`，把 bundle 拷到 Windows 後 `git clone ai-video-studio.bundle ai-video-studio`。轉場音效與 `anchor.wav` 已在 Git 裡。
   - 用壓縮包：**不要**帶 `node_modules`、`.venv`、`.venv-mlx`、`models`、`.remotion`、`build`、`out`（約 2.4 GB，Windows 會自己重裝／重產）。
2. **一鍵自動產片需要的 Antigravity Skill 不在本專案裡**：請把 Mac 的 `Project\.agents\` 整個資料夾也複製到 Windows 的 `Project\.agents\`（與 `07-Personal` 同一層）。
3. 把 Mac 上這 **4 個私密檔案**（不在 Git 裡，用隨身碟或私密雲端傳）放到 Windows 專案的**相同位置**：
   - `.env.local`（包含 Telegram Bot Token、Chat ID、Threads Token、Google Drive 資料夾 ID）
   - `.auth\google-client-secret.json`
   - `.auth\google-drive-token.json`
   - `.auth\google-youtube-token.json`
   - （選配）Muse 登入狀態 `.auth\browser-profile\` 不建議搬，Windows 上重新執行 `npm run auth:muse` 登入即可

### 步驟 2：雙擊一鍵安裝所有環境
進到 `scripts\windows\` 資料夾，直接滑鼠左鍵雙擊：
- 👉 **`1-安裝環境.bat`**

它會自動完成：
- 用 `winget` 安裝 **Git、Node.js LTS、Python 3.11、FFmpeg、Google Chrome、Cloudflared**（已裝過會自動跳過）
- 自動重新載入 PATH，建立 Python 虛擬環境 `.venv` 並安裝 `google-api-python-client`、`google-auth-oauthlib`、`edge-tts`、`soundfile`、`zhconv`
- 自動執行 `npm install` 與 `npm run typecheck` 確認 Remotion 編譯無誤

### 步驟 3：雙擊一鍵建置流程＋開機自動啟動＋即時測試
確認步驟 1 的 4 個私密檔案已經放好後，直接雙擊：
- 👉 **`2-一鍵建置並啟動開機流程.bat`**

它會自動完成：
1. 驗證 YouTube（確認綁定 **AI 條條通**）、Threads（確認綁定 **@goodday.02270909**）、Facebook 粉專與 Telegram Bot 連線，並檢查 Antigravity Skill 是否就位
2. 註冊兩個 **Windows 工作排程器**（無黑框、斷線自動重啟、每次開機登入即自動運作）：
   - `AIVideoStudio-TelegramBot`：背景監聽選題、審片核准、退回刪除＋收集修改意見、自動喚醒產片
   - `AIVideoStudio-DailyTopics-0900`：每天早上 **09:00** 自動蒐集 5 大熱門 AI 話題推播至 Telegram
3. 若 Windows 有安裝 Antigravity，自動在 Windows「啟動」資料夾建立開機捷徑，讓手機點選話題時能無人值守全自動產片
4. 立即傳送一則 **`🖥️✅ AI 條條通 Windows 影音工廠上線就緒！`** 測試通知到你的手機 Telegram！

> ⚠️ **防搶單提醒**：當 Windows 上線後，請停掉 Mac 上舊的 Telegram Bot（在 Mac 終端機執行 `kill $(cat .auth/logs/tgbot.pid)`），避免兩台電腦同時搶收同一個 Telegram Bot 的按鈕。

---

## 📋 Windows 適用指令總表（PowerShell / CMD 皆可直接執行）

| 功能 | Windows 指令 | 說明 |
|---|---|---|
| **一鍵安裝環境** | `npm run win:setup` 或雙擊 `1-安裝環境.bat` | 自動裝好所有軟體與依賴 |
| **一鍵建置＋開機啟動** | `npm run win:deploy` 或雙擊 `2-一鍵建置並啟動開機流程.bat` | 健檢帳號＋建立開機排程＋啟動 |
| **查看背景機器人狀態** | `npm run win:bot:status` | 顯示開機排程與上次／下次執行時間 |
| **查看機器人即時 Log** | `npm run win:bot:logs` | 檢視最近 40 筆 `.auth\logs\tgbot.log` |
| **手動重啟 / 停止機器人** | `npm run win:bot:start` / `npm run win:bot:stop` | 立即啟動或暫停背景監聽 |
| **移除開機自動啟動** | `npm run win:bot:uninstall` | 移除兩個排程與開機捷徑 |
| **自動配音（免費台灣男聲）** | `npm run tts:auto -- episodes/<ep>/episode.json` | Windows 自動走 `edge-tts` (`zh-TW-YunJheNeural`，免顯卡) |
| **只重配單一場景** | `npm run tts:auto -- episodes/<ep>/episode.json --only S05C` | 局部修改台詞快速重配 |
| **影片預覽工作台** | `npm run studio` | 開啟 Remotion Studio 預覽畫面 |
| **渲染 10 分鐘正片 / 短片 / 封面** | `npm run render:ep02:10min` / `npm run render:ep02:shorts` / `npm run still:ep02:thumb` | H.264 MP4 / PNG 輸出 |
| **手動送審（上傳 Drive + 推播 Telegram）** | `npm run publish:review` | 推送審片核准卡片到手機 |
| **立刻抓 5 大熱門 AI 話題** | `npm run topics:daily` | 推播 5 選 1 按鈕卡片到 Telegram |
| **驗證 YouTube / Threads 綁定** | `npm run whoami:youtube` / `npm run whoami:threads` | 確認帳號為 `AI 條條通` / `goodday.02270909` |
| **改用 Cloudflare Tunnel 模式（選配）** | `npm run publish:bot` | 自動執行 PowerShell 版 `start-tunnel-bot.ps1` |
| **重新登入 Google Drive / YouTube** | `npm run auth:drive` / `npm run auth:youtube` | 僅在 Token 過期或換帳號時需要 |

---

## ⚠️ Windows 與 Mac 的已知差異

| 項目 | Mac | Windows |
|---|---|---|
| 配音聲線 | Qwen3-TTS MLX 聲紋克隆（`public/voices/anchor.wav` 主播聲） | Edge Neural TTS `zh-TW-YunJheNeural`（**聲音和 Mac 不同**，同一頻道混用會不一致） |
| BGM／3D 插畫（ComfyUI） | 本機 ComfyUI `127.0.0.1:8188` | 需另外安裝 ComfyUI（需 NVIDIA 顯卡），或借用 Mac：Mac 的 ComfyUI 要用 `--listen 0.0.0.0` 啟動，Windows 執行前先在 PowerShell 設 `$env:COMFY_URL="http://<Mac 的區網 IP>:8188"` |
| 背景機器人 | `install-bot-autostart.sh`（nohup，重開機需重跑） | 工作排程器：登入後自動啟動、斷線自動重啟 |
| 每日 09:00 選題推播 | 機器人內建（`.env.local` 的 `DAILY_TOPICS_TIME`，預設 09:00） | `AIVideoStudio-DailyTopics-0900` 排程＋機器人內建（同一天只會推一次） |

> 同一個 Telegram Bot 一次只能有一台電腦在收訊息：Windows 上線後務必停掉 Mac 的機器人。
