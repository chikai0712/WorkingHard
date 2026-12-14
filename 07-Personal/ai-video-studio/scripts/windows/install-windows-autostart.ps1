# ==============================================================================
# AI 條條通 — Windows 開機自動常駐排程安裝腳本 (install-windows-autostart.ps1)
# 自動建立並立即啟動：
#   1. AIVideoStudio-TelegramBot      : 開機登入後自動背景無黑框常駐（選題／審片／退件修復／自動上架）
#   2. AIVideoStudio-DailyTopics-0900 : 每天早上 09:00 自動蒐集 5 大熱門 AI 話題推播到 Telegram
#   3. (選配) Antigravity 開機啟動捷徑  : 若 Windows 已裝 Antigravity，自動加入「啟動」資料夾以支援一鍵產片
# ==============================================================================
param(
    [switch]$SkipAntigravityStartup
)

$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8

$ProjectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$PythonW = Join-Path $ProjectRoot ".venv\Scripts\pythonw.exe"
$PythonExe = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
$LogDir = Join-Path $ProjectRoot ".auth\logs"
New-Item -ItemType Directory -Force -Path $LogDir | Out-Null

if (-not (Test-Path $PythonExe)) {
    throw "找不到 .venv\Scripts\python.exe！請先雙擊 1-安裝環境.bat 完成環境安裝。"
}

$RunnerExe = if (Test-Path $PythonW) { $PythonW } else { $PythonExe }
$BotScript = Join-Path $ProjectRoot "scripts\publish\telegram-approval-bot.py"
$TopicsScript = Join-Path $ProjectRoot "scripts\publish\daily-ai-topics.py"

# 1. Register Telegram Approval & One-Tap Production Bot (Runs at Logon, hidden, UTF-8, auto-restarts)
$BotTaskName = "AIVideoStudio-TelegramBot"
$BotAction = New-ScheduledTaskAction `
    -Execute $RunnerExe `
    -Argument "-X utf8 -u `"$BotScript`" --serve --mode polling" `
    -WorkingDirectory $ProjectRoot

$BotTrigger = New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME
$BotSettings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -StartWhenAvailable `
    -ExecutionTimeLimit ([TimeSpan]::Zero) `
    -RestartCount 999 `
    -RestartInterval (New-TimeSpan -Minutes 1)

Register-ScheduledTask `
    -TaskName $BotTaskName `
    -Action $BotAction `
    -Trigger $BotTrigger `
    -Settings $BotSettings `
    -Description "AI 條條通 Telegram 審片、退件自動修復與一鍵點選自動產片背景機器人" `
    -Force | Out-Null

# 2. Register Daily 09:00 AM Top-5 Hot AI Topics Push
$TopicsTaskName = "AIVideoStudio-DailyTopics-0900"
$TopicsAction = New-ScheduledTaskAction `
    -Execute $RunnerExe `
    -Argument "-X utf8 `"$TopicsScript`" --send" `
    -WorkingDirectory $ProjectRoot

$TopicsTrigger = New-ScheduledTaskTrigger -Daily -At "09:00"
$TopicsSettings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -StartWhenAvailable

Register-ScheduledTask `
    -TaskName $TopicsTaskName `
    -Action $TopicsAction `
    -Trigger $TopicsTrigger `
    -Settings $TopicsSettings `
    -Description "每天早上 09:00 自動蒐集 5 大熱門 AI 話題並推播至 Telegram" `
    -Force | Out-Null

# 3. Optional: Auto-start Antigravity at Windows Logon so mobile 1-tap production works immediately after boot
if (-not $SkipAntigravityStartup) {
    $AgExe = $null
    foreach ($cand in @(
        "$env:LOCALAPPDATA\Programs\Antigravity\Antigravity.exe",
        "$env:ProgramFiles\Antigravity\Antigravity.exe"
    )) {
        if (Test-Path $cand) { $AgExe = $cand; break }
    }
    if ($AgExe) {
        $StartupDir = [Environment]::GetFolderPath("Startup")
        $ShortcutPath = Join-Path $StartupDir "Antigravity-AI-Video-Studio.lnk"
        $WshShell = New-Object -ComObject WScript.Shell
        $Shortcut = $WshShell.CreateShortcut($ShortcutPath)
        $Shortcut.TargetPath = $AgExe
        $Shortcut.WorkingDirectory = (Split-Path $AgExe)
        $Shortcut.Description = "AI 條條通 — 開機自動啟動 Antigravity 以支援 Telegram 一鍵全自動產片"
        $Shortcut.Save()
        Write-Host "[OK] 已建立 Antigravity 開機自動啟動捷徑：$ShortcutPath" -ForegroundColor Green
    } else {
        Write-Host "[INFO] 尚未偵測到 Windows 版 Antigravity，若之後安裝完成可再執行一次本腳本加入開機啟動。" -ForegroundColor Yellow
    }
}

# Start the Telegram Bot immediately right now!
Stop-ScheduledTask -TaskName $BotTaskName -ErrorAction SilentlyContinue
Start-Sleep -Seconds 1
Start-ScheduledTask -TaskName $BotTaskName

Write-Host "`n[OK] Windows 開機自動作業排程已全部安裝並立即啟動！" -ForegroundColor Green
Write-Host "   1) $BotTaskName      -> 每次開機登入自動在背景監聽 Telegram（無黑框、斷線自動重啟）" -ForegroundColor Cyan
Write-Host "   2) $TopicsTaskName   -> 每天早上 09:00 自動推播 5 大熱門 AI 話題" -ForegroundColor Cyan
Write-Host "   Log 紀錄檔位置       -> $LogDir\tgbot.log" -ForegroundColor Gray
Write-Host "   管理指令             -> npm run win:bot:status / npm run win:bot:logs / npm run win:bot:stop" -ForegroundColor Gray
