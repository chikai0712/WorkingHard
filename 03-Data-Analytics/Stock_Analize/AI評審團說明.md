# AI 評審團（多模型交互判斷）

讓 Claude、OpenAI（Codex）、Gemini 對同一檔台股做獨立判斷，再互相審查，最後整合成一個有信心分數的結論。只做研究判斷，**不會下單**。

## 流程

1. **組資料包**：從資料庫讀日 K（不足時向 TWSE 補抓 6 個月），算 MA / RSI / KD / MACD / 布林 / 量比 / IBS、選股規則分數、最新三大法人、你的持股成本與停損停利。
2. **第一輪**：三個模型同時、獨立判斷，輸出 `direction / confidence / action / reasons / risk / invalid_if`。
3. **第二輪（交互評審）**：每個模型看到其他人的**匿名**意見（分析師A、B），檢查對方理由、決定維持或修正，並寫一句 `critique`。
4. **整合**：依信心加權投票決定方向。
   - 全體一致 → `consensus`；過半 → `majority`；沒有多數 → `split`
   - 整合信心 = 同方向模型平均信心 × 同意比例
   - `split`、只剩一個模型、或信心 < `AI_MIN_CONFIDENCE`（預設 0.6）→ 強制降級為「觀察」
5. **存檔**：每次判斷完整寫入 `ai_judgments` 表，可回溯；可選擇推播 Telegram。

## 設定（本機 CLI，不用 API）

評審團直接呼叫你電腦上**已登入**的三個 CLI，用的是你的訂閱額度，不需要也不會使用 API key（就算環境裡有 key，也會在呼叫 CLI 前移除，避免改走 API 計費）。

| 成員 | 安裝 | 登入 |
| --- | --- | --- |
| Claude | `npm i -g @anthropic-ai/claude-code` | 執行 `claude`，用 Claude 帳號登入 |
| Codex | `npm i -g @openai/codex` | 執行 `codex`，用 ChatGPT 帳號登入 |
| Gemini | `curl -fsSL https://antigravity.google/cli/install.sh \| bash`（Antigravity CLI，指令 `agy`） | 執行 `agy`，用 Google 帳號登入 |

1. 把 `backend/.env.ai.example` 複製進 `backend/.env`
2. 執行 `cd backend && python scripts/check_ai_cli.py`，三個都顯示 ✓ 才算完成
3. 啟動後端，前端 `/ai` 頁上方會列出三位成員

> Google 已於 2026-06-18 停止個人帳號使用舊的 Gemini CLI。系統會優先找 `agy`，找不到才用舊的 `gemini` 指令。

CLI 的執行方式：每次在一個空的暫存資料夾裡跑、只問答不給工具權限（Codex 為唯讀沙箱），所以不會動到你的專案檔案。單次判斷約 1～5 分鐘（兩輪、三個 CLI 同時跑）。

## 台股大盤（加權指數）

前端 `/ai` 頁最上方是大盤區塊，資料來源：

| 資料 | 來源 |
| --- | --- |
| 即時報價、上市櫃漲跌家數、法人累積進出 | [HiStock 台股大盤](https://histock.tw/台股大盤)（快取 60 秒） |
| 加權指數日 K（量 = 成交金額億元）與技術指標 | TWSE 官方 `MI_5MINS_HIST`、`FMTQIK` |
| 三大法人期貨淨額、台指期未平倉、融資融券 | 本機資料庫既有的期貨爬蟲資料（有才帶入） |

按「AI 判斷大盤」或在代號欄輸入 `TAIEX`（也接受「大盤」、`^TWII`），評審團會用上述全部資料判斷大盤方向，可作為台指期方向參考。
收盤後排程預設會**先判斷大盤**，再跑持股與重點關注（`AI_SCHEDULE_MARKET=false` 可關閉）。

### 一個月籌碼（存在資料庫）

HiStock 三個子頁每頁只顯示近 30 個交易日，所以系統**每天收盤後存一筆到資料庫**（`market_chip_daily` 表，每天一列），時間越久累積越多，不受網頁 30 天限制。第一次抓取會一次回補約 30 天。

| 子頁 | 存的欄位 |
| --- | --- |
| [三大法人](https://histock.tw/stock/three.aspx) | 上市三大法人現貨買賣超（億）、台指期三大法人未平倉（口）、十大交易人 |
| [選擇權](https://histock.tw/stock/optionthree.aspx) | 三大法人交易淨額、未平倉與昨日差異、交易量 / 未平倉 P/C 比 |
| [融資融券](https://histock.tw/stock/three.aspx?m=mg) | 融資餘額與增減（億）、融券餘額與增減（張）、成交金額（億） |

AI 判斷大盤時，會拿到最近 22 個交易日（約一個月，`AI_MARKET_HISTORY_DAYS` 可調）的每日明細，加上預先算好的摘要：外資現貨 5/20 日累計與連買連賣天數、外資期貨未平倉 5/20 日變化、P/C 比與月均、融資 20 日增減等。不需要另外訓練或匯入模型，資料是每次判斷時放進提示詞給三個 AI 讀。

- 存檔排程：週一到週五 16:20，21:30 補抓（`CHIPS_UPDATE_CRON`），由 `workers.crawler` 執行，不需要 AI
- 手動：前端大盤區塊「更新籌碼」，或 `POST /api/market/chips/update`
- 查詢：`GET /api/market/chips?days=60`

試抓：`cd backend && python scripts/check_market.py`（會順便把籌碼存進資料庫）。HiStock 沒有公開 API，改版時解析可能失效；原始頁面會存到 `backend/data/histock_market_last.html`，把它給我就能修。

## 觀察名單自動評審

收盤後（預設週一到週五 16:50，由獨立的 `workers.judge` 執行，見 `系統架構說明.md`）自動對大盤、「持股」與「重點關注」跑評審團：

1. 增量更新最近一個月日 K（會覆蓋盤中寫入的未收盤 K 棒）
2. 每檔跑完整兩輪評審並存檔（`trigger=schedule`）
3. Telegram 推一則**總覽**，再只對**重點個股**推詳細內容。重點 = 未被降級的「布局 / 減碼」、方向與上一次不同、收盤觸及停損或停利

手動觸發：前端 `/ai` 頁的「立即跑一次」，或 `POST /api/ai/run-watchlist`。
用量：每檔 6 次 CLI 呼叫（3 模型 × 2 輪），20 檔約 120 次，會計入各家訂閱的使用額度。
排程必須在有登入 CLI 的電腦（你的 Mac）上跑，而且那個時間電腦要開著；找不到 CLI 時 `workers.judge` 會在 `/system` 頁顯示錯誤，不影響其他功能。

## API

| 方法 | 路徑 | 說明 |
| --- | --- | --- |
| GET | `/api/ai/providers` | 可用成員與不可用原因（例如找不到哪個 CLI） |
| POST | `/api/ai/judge/{symbol}?cross_review=true&fetch=true&notify=false` | 執行判斷 |
| GET | `/api/ai/judgments?symbol=2330` | 歷史紀錄 |
| GET | `/api/ai/judgments/{id}` | 單筆完整內容（含兩輪各模型意見） |
| GET/PUT/DELETE | `/api/watchlist` | 觀察名單與持股（`kind`: holding / focus / watch） |
| POST | `/api/ai/run-watchlist?kinds=holding,focus&notify=true` | 手動跑觀察名單（背景執行） |
| GET | `/api/ai/run-watchlist/last` | 最近一次批次結果 |
| GET | `/api/market/chips?days=22` | 資料庫裡的大盤每日籌碼與摘要 |
| POST | `/api/market/chips/update` | 立即抓三個籌碼子頁並存檔 |
| GET | `/api/market/overview?refresh=false` | 大盤即時報價、漲跌家數、法人累積、技術面、期貨籌碼 |
| GET | `/api/screener?tag=buy_signal` | 對名單跑選股規則（移植自 tw-stock-analyzer） |

前端：`/ai` 頁面（儀表板右上角「AI 評審團」）。

## 新增的檔案

- `backend/ai_judge/`：schema、providers、prompts、panel（兩輪評審＋整合）、context、service
- `backend/data_adapters/`：統一資料介面、TWSE、TPEx、上市櫃自動判別（`taiwan.py`）
- `backend/screener/rules.py`：選股評分規則
- `backend/database/models_ai.py`：`watchlist_items`、`ai_judgments`
- `backend/api/ai.py`、`watchlist.py`、`screener.py`
- `backend/ai_judge/watchlist_runner.py`、`backend/scheduler/ai_tasks.py`：觀察名單批次判斷與排程
- `backend/scripts/check_ai_cli.py`：檢查三個 CLI 是否可用
- `backend/tests/`：22 個測試（假模型、假 CLI、假資料源，不會真的呼叫 AI）
- `frontend/src/views/AIJudge.vue`、`frontend/src/services/aiApi.js`

修改：`main.py`（註冊路由）、`database/session.py`（建表）、`scheduler/tasks.py`（掛 AI 排程）、`router/index.js`、`Dashboard.vue`（加入口按鈕）。

## 注意

- 上市（TWSE）與上櫃（TPEx）自動判別：先查上市、查不到再查上櫃，結果會記住。上櫃新舊兩版 API 都支援。
- TWSE 每次請求間隔 3 秒、TPEx 2 秒；第一次判斷某檔股票約多花 20 秒補資料。三大法人資料同一天只抓一次。
- 想指定模型時設定 `CLAUDE_CLI_MODEL` 等變數，留空就用各 CLI 自己的預設。
