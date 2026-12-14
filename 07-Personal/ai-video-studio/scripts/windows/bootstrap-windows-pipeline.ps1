# ==============================================================================
# AI 條條通 — Windows 一鍵建置完整流程＋開機自動啟動＋連線健檢 (bootstrap-windows-pipeline.ps1)
# 一鍵完成：
#   1) 檢查環境（若尚未安裝 .venv / node_modules 自動呼叫 setup-windows.ps1）
#   2) 檢查 4 個私密憑證檔（.env.local 與 .auth\google-*.json）
#   3) 驗證 YouTube（AI 條條通）、Threads（@goodday.02270909）、Telegram Bot 連線
#   4) 註冊並啟動 Windows 開機自動常駐排程（Telegram 機器人 + 每日 09:00 熱門話題）
#   5) 傳送「Windows 影音工廠上線就緒」確認訊息到你的 Telegram！
#
# 使用方式：
#   直接雙擊 scripts\windows\2-一鍵建置並啟動開機流程.bat
#   或在專案目錄執行：npm run win:deploy
# ==============================================================================
$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8

$ProjectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
Set-Location $ProjectRoot
$env:PYTHONUTF8 = "1"
$env:PYTHONIOENCODING = "utf-8"

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  AI 條條通 — Windows 一鍵建置並啟動開機流程 (Step 2 / 2)" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "專案目錄：$ProjectRoot`n" -ForegroundColor Gray

# Step 1: Ensure environment is installed
$VenvPy = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $VenvPy) -or -not (Test-Path (Join-Path $ProjectRoot "node_modules"))) {
    Write-Host "[自動補裝] 偵測到環境尚未建置，先自動執行 setup-windows.ps1..." -ForegroundColor Yellow
    & (Join-Path $PSScriptRoot "setup-windows.ps1")
}

New-Item -ItemType Directory -Force -Path (Join-Path $ProjectRoot ".auth\logs") | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $ProjectRoot "out") | Out-Null

# Step 2: Check private config & OAuth tokens
Write-Host "[1/4] 檢查私密設定檔與憑證..." -ForegroundColor Cyan
$MissingFiles = @()

if (-not (Test-Path ".env.local")) {
    if (Test-Path ".env.local.example") {
        Copy-Item ".env.local.example" ".env.local"
        Write-Host "[WARN] 尚未找到 .env.local，已先從範本建立空檔。" -ForegroundColor Yellow
    }
    $MissingFiles += ".env.local"
} else {
    Write-Host "[OK] .env.local 存在" -ForegroundColor Green
}

foreach ($f in @("google-client-secret.json", "google-drive-token.json", "google-youtube-token.json")) {
    $rel = Join-Path ".auth" $f
    if (-not (Test-Path $rel)) {
        $MissingFiles += $rel
        Write-Host "[缺檔] $rel" -ForegroundColor Red
    } else {
        Write-Host "[OK] $rel 存在" -ForegroundColor Green
    }
}

# Antigravity workspace Skill (lives two levels above this project, NOT inside it)
$SkillPath = Join-Path $ProjectRoot "..\..\.agents\skills\ai-video-production\SKILL.md"
if (Test-Path $SkillPath) {
    Write-Host "[OK] Antigravity Skill ai-video-production 存在" -ForegroundColor Green
} else {
    Write-Host "[WARN] 找不到 Antigravity Skill：$SkillPath" -ForegroundColor Yellow
    Write-Host "       手機一鍵自動產片需要它。請把 Mac 上 Project\.agents\ 整個資料夾複製到 Windows 的 Project\.agents\（與 07-Personal 同一層）。" -ForegroundColor Yellow
}

if ($MissingFiles.Count -gt 0) {
    Write-Host "`n[注意] 以下私密檔案尚未從 Mac 複製過來（不會存進 Git）：" -ForegroundColor Red
    foreach ($m in $MissingFiles) {
        Write-Host "   -> $ProjectRoot\$m" -ForegroundColor Yellow
    }
    Write-Host "`n請先透過隨身碟 / 雲端私密資料夾把上面這幾個檔案貼到對應位置，再重新雙擊 2-一鍵建置並啟動開機流程.bat！" -ForegroundColor White
    Write-Host "（若你想直接在 Windows 重新登入 Google OAuth，也只需要先複製 .env.local 與 .auth\google-client-secret.json，再執行 npm run auth:drive 與 npm run auth:youtube）" -ForegroundColor Gray
    exit 1
}

# Step 3: Live API health checks
Write-Host "`n[2/4] 驗證帳號綁定與 API 連線..." -ForegroundColor Cyan

Write-Host "  -> 檢查 YouTube 頻道綁定..." -ForegroundColor Gray
& $VenvPy scripts\publish\upload-youtube.py --whoami
if ($LASTEXITCODE -ne 0) {
    Write-Host "[WARN] YouTube 授權驗證失敗，若 Token 過期可執行：npm run auth:youtube" -ForegroundColor Yellow
}

Write-Host "  -> 檢查 Threads 帳號綁定..." -ForegroundColor Gray
& $VenvPy scripts\publish\post-threads.py --whoami
if ($LASTEXITCODE -ne 0) {
    Write-Host "[WARN] Threads Token 驗證失敗（不影響 YouTube 發布，請檢查 .env.local 內的 THREADS_ACCESS_TOKEN）" -ForegroundColor Yellow
}

Write-Host "  -> 檢查 Facebook 粉專綁定..." -ForegroundColor Gray
& $VenvPy scripts\publish\post-facebook.py --whoami
if ($LASTEXITCODE -ne 0) {
    Write-Host "[WARN] Facebook 粉專 Token 驗證失敗或尚未設定（不影響 YouTube 發布，請檢查 .env.local 內的 FACEBOOK_PAGE_ACCESS_TOKEN）" -ForegroundColor Yellow
}

Write-Host "  -> 檢查 LinkedIn 綁定（選用）..." -ForegroundColor Gray
& $VenvPy scripts\publish\post-linkedin.py --whoami
if ($LASTEXITCODE -ne 0) {
    Write-Host "[INFO] LinkedIn 尚未設定或 Token 過期（選用功能；設定方式見 scripts\publish\LINKEDIN_SETUP.md，登入：npm run auth:linkedin）" -ForegroundColor Yellow
}

Write-Host "  -> 檢查 Telegram Bot 與發送上線測試通知..." -ForegroundColor Gray
$PingCode = @"
import json, platform, urllib.request
from pathlib import Path
import sys
sys.path.insert(0, str(Path('scripts/publish').resolve()))
from common import load_env_local, require_env, find_agentapi_bin
env = load_env_local()
token = require_env(env, 'TELEGRAM_BOT_TOKEN')
chat_id = require_env(env, 'TELEGRAM_ALLOWED_CHAT_ID')
me = json.loads(urllib.request.urlopen(f'https://api.telegram.org/bot{token}/getMe', timeout=15).read().decode('utf-8'))
bot_user = me.get('result', {}).get('username', 'unknown')
ag = '已就緒（支援一鍵自動產片）' if find_agentapi_bin() else '未偵測到（開機後開啟 Antigravity 即可）'
text = (
    f'🖥️✅ <b>AI 條條通 Windows 影音工廠上線就緒！</b>\n\n'
    f'💻 主機：{platform.node()}\n'
    f'🤖 Bot：@{bot_user}\n'
    f'⚡ 自動開工引擎：{ag}\n'
    f'⏰ 排程：開機自動常駐 + 每日 09:00 推播 5 大熱門 AI 話題\n\n'
    f'💡 隨時傳 <code>/topics</code> 或 <code>/status</code> 測試！'
)
data = json.dumps({'chat_id': chat_id, 'text': text, 'parse_mode': 'HTML'}).encode('utf-8')
req = urllib.request.Request(f'https://api.telegram.org/bot{token}/sendMessage', data=data, headers={'Content-Type': 'application/json'})
urllib.request.urlopen(req, timeout=15).read()
print(f'[OK] Telegram Bot @{bot_user} 連線正常，已傳送上線通知至手機！')
"@
& $VenvPy -c $PingCode
if ($LASTEXITCODE -ne 0) {
    throw "Telegram Bot 連線失敗，請檢查 .env.local 中的 TELEGRAM_BOT_TOKEN 與 TELEGRAM_ALLOWED_CHAT_ID！"
}

# Step 4: Register & Start Windows Boot Auto-Start Tasks
Write-Host "`n[3/4] 建置 Windows 開機自動作業排程並立即啟動..." -ForegroundColor Cyan
& (Join-Path $PSScriptRoot "install-windows-autostart.ps1")

# Step 5: Verify running state
Write-Host "`n[4/4] 檢查排程即時狀態..." -ForegroundColor Cyan
Start-Sleep -Seconds 2
& (Join-Path $PSScriptRoot "manage-windows-bot.ps1") -Action status

Write-Host "`n============================================================" -ForegroundColor Green
Write-Host "  全部建置完成！從現在起只要打開這台 Windows 電腦就會自動作業！" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Green
Write-Host "日常操作方式：" -ForegroundColor White
Write-Host "  - 每天早上 09:00 手機 Telegram 自動收到 5 大熱門 AI 話題，點一下按鈕就開工" -ForegroundColor White
Write-Host "  - 隨時傳 /topics 可立即抓最新話題；傳 /status 可看目前進度" -ForegroundColor White
Write-Host "  - 重要提醒：若 Mac 上舊的機器人還在跑，請停掉 Mac 的，避免兩台同時搶收 Telegram 按鈕！" -ForegroundColor Yellow
Write-Host "    （Mac 終端機執行：kill `$(cat .auth/logs/tgbot.pid)）" -ForegroundColor Yellow
