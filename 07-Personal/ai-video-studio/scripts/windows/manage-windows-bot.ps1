# ==============================================================================
# AI 條條通 — Windows 背景機器人管理腳本 (manage-windows-bot.ps1)
# 使用方式：
#   npm run win:bot:status
#   npm run win:bot:logs
#   npm run win:bot:start
#   npm run win:bot:stop
#   npm run win:bot:uninstall
# ==============================================================================
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet("start", "stop", "status", "logs", "uninstall")]
    [string]$Action
)

$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8

$ProjectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$BotTaskName = "AIVideoStudio-TelegramBot"
$TopicsTaskName = "AIVideoStudio-DailyTopics-0900"
$LogFile = Join-Path $ProjectRoot ".auth\logs\tgbot.log"

switch ($Action) {
    "start" {
        Start-ScheduledTask -TaskName $BotTaskName
        Write-Host "[OK] 已啟動 Windows 背景排程：$BotTaskName" -ForegroundColor Green
    }
    "stop" {
        Stop-ScheduledTask -TaskName $BotTaskName -ErrorAction SilentlyContinue
        Get-CimInstance Win32_Process -Filter "Name='pythonw.exe' OR Name='python.exe'" |
            Where-Object { $_.CommandLine -like "*telegram-approval-bot.py*" } |
            ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
        Write-Host "[OK] 已停止 Telegram 背景監聽機器人。" -ForegroundColor Yellow
    }
    "status" {
        foreach ($name in @($BotTaskName, $TopicsTaskName)) {
            $t = Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue
            if ($t) {
                $info = Get-ScheduledTaskInfo -TaskName $name
                Write-Host ("  - {0,-32} 狀態: {1,-10} 上次執行: {2}  下次執行: {3}" -f $name, $t.State, $info.LastRunTime, $info.NextRunTime) -ForegroundColor Cyan
            } else {
                Write-Host ("  - {0,-32} 尚未安裝（請先執行 2-一鍵建置並啟動開機流程.bat）" -f $name) -ForegroundColor Yellow
            }
        }
    }
    "logs" {
        if (Test-Path $LogFile) {
            Write-Host "=== 最近 40 筆 Log ($LogFile) ===" -ForegroundColor Cyan
            Get-Content $LogFile -Tail 40 -Encoding UTF8
        } else {
            Write-Host "[INFO] 尚未產生 Log 檔案：$LogFile" -ForegroundColor Yellow
        }
    }
    "uninstall" {
        Stop-ScheduledTask -TaskName $BotTaskName -ErrorAction SilentlyContinue
        Unregister-ScheduledTask -TaskName $BotTaskName -Confirm:$false -ErrorAction SilentlyContinue
        Unregister-ScheduledTask -TaskName $TopicsTaskName -Confirm:$false -ErrorAction SilentlyContinue
        $ShortcutPath = Join-Path ([Environment]::GetFolderPath("Startup")) "Antigravity-AI-Video-Studio.lnk"
        if (Test-Path $ShortcutPath) { Remove-Item $ShortcutPath -Force }
        Write-Host "[OK] 已完整移除 Windows 開機排程與啟動捷徑。" -ForegroundColor Green
    }
}
