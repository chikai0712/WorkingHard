# 🍎 AI 條條通 — 新 Mac 一鍵搬家、安裝環境與開機自動作業指南

> **最佳實踐**：在新 Mac 上請把專案下載到 **`~/WorkingHard`**（**不要放 `~/Desktop`**），這樣 macOS 權限（TCC）不會擋住背景服務，腳本會自動幫你啟用**「重開機免手動、斷線自動重啟」的原生 LaunchAgent 開機常駐**！

---

## 📦 搬家前：在「舊 Mac」做 1 件事（打包私密憑證，約 10 秒）

私密憑證（Telegram／Google Drive／YouTube／Threads／Facebook 權杖）為了安全**不在 Git 裡**。請在舊 Mac 終端機執行：

```bash
cd /Users/ckchiu/Desktop/Project/07-Personal/ai-video-studio
npm run mac:pack-creds
```

- 會請你設定一組搬家密碼，並在桌面產出單一加密檔 **`~/Desktop/ai-video-studio-secrets.tar.gz.enc`**（含 `.env.local`、Google OAuth Token 與你的選題偏好／引擎設定，不含任何大型影片檔）。
- 把這個加密檔用 **AirDrop 或隨身碟** 傳到**新 Mac 的桌面**（`~/Desktop`）。

---

## 🚀 換電腦後：在「新 Mac」三步驟直接啟用（約 5～8 分鐘）

### 步驟 1：從 GitHub 下載完整專案（含永久 Skill 與所有集數）
打開新 Mac 的終端機，貼上這一行（若之後已合併進 `main`，去掉 `-b feat/...` 即可）：

```bash
git clone -b feat/ai-video-studio-pinned-topics-ep04 https://github.com/chikai0712/WorkingHard.git ~/WorkingHard
```

### 步驟 2：一鍵安裝環境與預先下載本機配音模型
在 Finder 打開 `~/WorkingHard/07-Personal/ai-video-studio/scripts/macos/` 雙擊 **`1-安裝環境與下載模型.command`**，或在終端機執行：

```bash
cd ~/WorkingHard/07-Personal/ai-video-studio
bash scripts/macos/setup-mac.sh
```

腳本會全自動完成：
1. 安裝 Homebrew（若尚未安裝）與 `git`、`node`（v20+）、`python@3.11`、`ffmpeg`、`cloudflared`、Claude Code CLI（備援引擎）
2. 建立 `.venv` 並裝齊 Google Drive／YouTube／Threads／Facebook／Telegram／B-Roll 所需套件
3. 偵測到 Apple Silicon（M1–M4）自動建立 `.venv-mlx`，裝好 `mlx-audio` 並**預先下載鎖定聲線模型 `Qwen3-TTS-12Hz-1.7B-Base-8bit`（約 2GB）**（Intel Mac 自動改走免費 Edge Neural TTS）
4. 安裝 Remotion 依賴、下載 Headless Chrome 並執行 `npm run typecheck` 驗證 0 錯誤

### 步驟 3：還原憑證、全平台健檢＋啟用開機自動啟動
確認加密憑證檔 `ai-video-studio-secrets.tar.gz.enc` 已放在新 Mac 的桌面，接著雙擊 **`2-還原憑證並啟動開機流程.command`**，或執行：

```bash
cd ~/WorkingHard/07-Personal/ai-video-studio
bash scripts/macos/bootstrap-mac-pipeline.sh
```

腳本會全自動完成：
1. 自動解密還原 `.env.local` 與 `.auth/*.json`（自動鎖定 `chmod 600` 權限）
2. 逐一實測驗證 **YouTube（AI 條條通）**、**Threads（@goodday.02270909）**、**Facebook 粉專（AI 條條通）**、**B-Roll API** 與 **AI 雙引擎（Antigravity + Claude Code）**
3. 自動安裝 **macOS LaunchAgent（`com.ai-video-studio.tgbot`）**，設定為登入自動啟動＋當掉自動重啟
4. 立即發送 **`🍎✅ AI 條條通 新 Mac 影音工廠上線就緒！`** 到你的手機 Telegram！

---

## ⚠️ 交接最後 2 件必做小事

1. **停掉舊 Mac 的 Telegram Bot（防兩台搶收按鈕！）**：
   新 Mac 上線收到通知後，請在**舊 Mac** 執行：
   ```bash
   cd /Users/ckchiu/Desktop/Project/07-Personal/ai-video-studio && npm run mac:bot:stop
   ```
2. **在新 Mac 登入 Antigravity（與選配 Claude Code）**：
   - 在新 Mac 開啟 **Antigravity** 登入並打開 `~/WorkingHard` 工作區（Telegram 點選話題就會自動優先喚醒 Antigravity 產片）。
   - 若要啟用 Claude Code 備援，在終端機跑一次 `claude` 完成登入即可。
   - 確認新 Mac 運作正常後，記得刪除兩台電腦桌面的 `ai-video-studio-secrets.tar.gz.enc`。

---

## 📋 新 Mac 常用管理指令

| 功能 | 指令 |
|---|---|
| 查看機器人運行狀態 | `npm run mac:bot:status` |
| 查看最近 Log 輸出 | `npm run mac:bot:logs` |
| 手動重啟機器人 | `npm run mac:bot:start` |
| 暫停機器人 | `npm run mac:bot:stop` |
| 移除開機自動啟動 | `npm run mac:bot:uninstall` |
| 驗證各平台綁定 | `npm run whoami:youtube` / `npm run whoami:threads` / `npm run whoami:facebook` |
| 檢查雙 AI 引擎 | `npm run agent:check` |
| 立即推播近 7 天熱門 Top 5 | `npm run topics:daily` |
