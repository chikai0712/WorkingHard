# job-hunter｜CK 職缺搜尋與履歷串接

插件式多來源職缺管線：各平台爬蟲獨立，資料先轉成統一格式再進資料庫，之後的去重、初篩、AI 評分、推播與履歷流程都不用因為新增平台而改寫。

```
Windows 工作排程器                       Claude 排程（Home 電腦）
07:20 main.py collect                    07:47 讀 exports/pending_scoring.json
  ├─ collectors/taiwan_104.py              依 CLAUDE_TASK.md 對照履歷原稿與事實總帳
  ├─ collectors/linkedin.py（jobspy）       評 A–F，寫 inbox/scores_<run_id>.json
  ├─ 統一格式 → SQLite → 跨平台去重
  ├─ 規則初篩（職稱、地點、薪資、硬性條件）
  └─ 匯出待評分清單
08:30 main.py notify  → 匯入評分 → Telegram 職缺頻道推播 A/B
週日  main.py check-expired → 下架職缺標 EXPIRED
```

狀態：`NEW → FILTERED_OUT／PENDING_SCORE → SCORED／HIGH_MATCH → NOTIFIED → SELECTED → RESUME_READY → APPLIED → INTERVIEW／CLOSED`，任何階段都可能變成 `EXPIRED`。

## 安裝（Home 電腦）

1. 安裝 Python 3.10 以上（勾選 Add to PATH）。
2. 放好兩個資料夾：
   - `C:\Projects\job-hunter`（本專案）
   - `C:\Projects\resume`：`git clone https://github.com/chikai0712/resume.git`（評分要讀履歷原稿與事實總帳）
   - 路徑不同就改 `config\search_profiles.yaml` 的 `paths.resume_repo`。
3. 在 job-hunter 資料夾執行：`powershell -ExecutionPolicy Bypass -File scripts\install_windows.ps1`
   會建立 `.venv`、安裝套件、跑離線測試，並註冊三個工作排程（JobHunter-Collect／Notify／CheckExpired）。
4. 建立職缺專用 Telegram bot 與頻道：
   - 在 Telegram 找 @BotFather → `/newbot` → 取得 token。
   - 建一個新頻道（例如「CK 職缺」），把 bot 加入並設為管理員。
   - 頻道 ID：公開頻道用 `@頻道帳號`；私人頻道先在頻道發一則訊息，再開 `https://api.telegram.org/bot<token>/getUpdates` 找 `-100` 開頭的 `chat.id`。
   - 填進 `.env` 的 `TELEGRAM_BOT_TOKEN`、`TELEGRAM_CHAT_ID`。
5. 試跑：
   ```
   .venv\Scripts\python.exe main.py diagnose 104
   .venv\Scripts\python.exe main.py diagnose linkedin --keyword "IT Director"
   .venv\Scripts\python.exe main.py collect --source 104 --keyword CIO
   .venv\Scripts\python.exe main.py notify --dry-run
   ```
6. Claude 排程：在 Claude 桌面版把「職缺 AI 評分」排程設為需要 Home 電腦，並連結 job-hunter 與 resume 兩個資料夾（任務內容見 `CLAUDE_TASK.md`）。

## 日常使用

| 想做的事 | 指令或說法 |
|---|---|
| 看今天推播了什麼 | Telegram 職缺頻道 |
| 看追蹤中的職缺 | `main.py show`、`main.py status` |
| 決定要投某一筆 | 在 Claude 說「幫我做 104_8abc1 的履歷」（Claude 會先執行 `main.py job 104_8abc1` 取 JD，再走 resume-from-jd 流程） |
| 履歷完成 | `main.py mark 104_8abc1 RESUME_READY --resume CK-Chiu__....html` |
| 已投遞／面試／結案 | `main.py mark <job_uid> APPLIED`（INTERVIEW、CLOSED 同理） |
| 不想看某家公司 | 加進 `filters.company_blacklist` |

## 新增平台（Phase 4）

1. 在 `jobhunter/collectors/` 新增 `cake.py`，繼承 `BaseCollector`，實作 `search(keyword)` 產出 `Job`。
2. 在 `collectors/__init__.py` 的 `REGISTRY` 登記。
3. 在 `config/search_profiles.yaml` 的 `sources` 加設定。後面的去重、評分、推播不用改。

## 注意

- LinkedIn 走免登入公開頁面（python-jobspy），不使用你的帳號；每次只抓少量，避免 429。
- 104 使用網站本身的 JSON API，若改版造成抓不到，先跑 `main.py diagnose 104` 看原始欄位，再調整 `taiwan_104.py` 的欄位對應。
- 兩個平台的使用條款都限制自動化抓取；請維持個人、低頻使用。
- `.env`、`data/`、`exports/`、`inbox/`、`logs/` 不進版控。
