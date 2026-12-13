# 雲端審核與自動發布設定手冊（Google Drive ➜ Telegram + Cloudflare Tunnel ➜ YouTube ＋ Threads）

> **安全原則**：所有 Token、OAuth 憑證與瀏覽器登入 Cookie 全數放在 `.env.local` 與 `.auth/`（已寫入 `.gitignore` 永久隔離），**絕不會存入任何明文密碼或推送至 GitHub**。

---

## 一、一次登入 Muse 並自動打碼截圖（零明文密碼）

1. 打開 `.env.local`，在 `PII_BLUR_STRINGS=` 填入你不希望曝光在截圖中的字詞（逗號分隔，如你的姓名、帳號或信箱前綴）。
2. 執行一次互動登入，在跳出的 Chrome 視窗正常登入你的 Meta 帳號（支援 2FA），進入 Muse 主畫面後關閉瀏覽器即可：
   ```bash
   cd /Users/ckchiu/Desktop/Project/07-Personal/ai-video-studio
   npm run auth:muse
   ```
3. 之後只要執行截圖指令，腳本就會自動複用 `.auth/browser-profile` 並自動把所有 Email、電話與指定個資模糊打碼：
   ```bash
   node scripts/capture-evidence.mjs https://muse.ai public/episodes/ep02-meta-muse/real-ui/01-home.png --profile=.auth/browser-profile --mask-pii
   ```

---

## 二、設定 Telegram 審核機器人 ＋ Cloudflare Tunnel（3 分鐘）

1. **建立 Bot**：在 Telegram 搜尋 `@BotFather` → 輸入 `/newbot` → 取得 `TELEGRAM_BOT_TOKEN` 填入 `.env.local`。
2. **鎖定僅限本人核准**：搜尋 `@userinfobot` → 取得你的數字 ID 填入 `TELEGRAM_ALLOWED_CHAT_ID`。
3. **自訂 Webhook 密鑰**：在 `.env.local` 填入一組隨機英數到 `TELEGRAM_WEBHOOK_SECRET`。
4. **安裝 Cloudflare Tunnel（本機一次）**：
   ```bash
   brew install cloudflared
   ```
5. **啟動 Cloudflare Tunnel ＋ Telegram Webhook 監聽器**：
   ```bash
   bash scripts/publish/start-tunnel-bot.sh
   ```
   *(若尚未安裝 `cloudflared`，也可先用免 Tunnel 模式：`python3 scripts/publish/telegram-approval-bot.py --serve --mode polling`)*

---

## 三、設定 Google Drive 與 YouTube Data API v3（共用同一個 Google OAuth）

1. 安裝 Google Python 套件（本機一次）：
   ```bash
   .venv/bin/pip install google-api-python-client google-auth-oauthlib
   ```
2. 前往 [Google Cloud Console](https://console.cloud.google.com/) 建立專案，啟用 **Google Drive API** 與 **YouTube Data API v3**。
3. 建立 **OAuth 2.0 用戶端 ID（應用程式類型選「桌面應用程式」）**，下載 JSON 存為：
   `.auth/google-client-secret.json`
4. 在 Google Drive 建立一個「YouTube 審片匣」資料夾，把網址列最後那串資料夾 ID 填入 `.env.local` 的 `GOOGLE_DRIVE_REVIEW_FOLDER_ID`。

---

## 四、設定 Threads Graph API（自動發文導流到 YouTube）

1. 前往 Meta for Developers 建立應用程式並啟用 **Threads API**（權限：`threads_basic`、`threads_content_publish`）。
2. 將取得的 `THREADS_USER_ID` 與長期 `THREADS_ACCESS_TOKEN` 填入 `.env.local`。

---

## 五、一鍵送審與自動發布流程

```bash
# Step 1：上傳成片與封面至 Google Drive，取得預覽連結
DRIVE_JSON=$(.venv/bin/python scripts/publish/upload-gdrive.py episodes/ep02-meta-muse-10min/episode.json)

# Step 2：推送審核卡片到你的 Telegram（手機直接看 Drive 預覽並按「✅ 核准公開」）
python3 scripts/publish/telegram-approval-bot.py --send episodes/ep02-meta-muse-10min/episode.json --drive-url "<貼上 Drive 連結>"
```
按下 **✅ 核准公開** 後，系統會自動上傳 10 分鐘長片＋封面＋15 段章節到 YouTube，拿到正式 `youtu.be` 連結後自動在 Threads 發簡短導流介紹文並把網址回傳到你的 Telegram！
