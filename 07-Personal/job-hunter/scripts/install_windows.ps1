# job-hunter Windows 安裝：建立虛擬環境、安裝套件、註冊工作排程器
# 用法（在 job-hunter 資料夾內以一般權限執行 PowerShell）：
#   powershell -ExecutionPolicy Bypass -File scripts\install_windows.ps1
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

Write-Host "1) 建立虛擬環境 .venv"
if (-not (Test-Path ".venv")) { py -3 -m venv .venv }
$Py = Join-Path $Root ".venv\Scripts\python.exe"
& $Py -m pip install --upgrade pip | Out-Null
& $Py -m pip install -r requirements.txt

Write-Host "2) 設定檔"
if (-not (Test-Path ".env")) { Copy-Item ".env.example" ".env"; Write-Host "   已建立 .env，請填入 TELEGRAM_BOT_TOKEN 與 TELEGRAM_CHAT_ID" }
New-Item -ItemType Directory -Force -Path data, exports, inbox, logs | Out-Null

Write-Host "3) 註冊工作排程器（週一到週五）"
$Settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -DontStopIfGoingOnBatteries -AllowStartIfOnBatteries -ExecutionTimeLimit (New-TimeSpan -Hours 1)
function Add-JobTask($Name, $Arg, $Trigger) {
    $Action = New-ScheduledTaskAction -Execute $Py -Argument "main.py $Arg" -WorkingDirectory $Root
    Register-ScheduledTask -TaskName $Name -Action $Action -Trigger $Trigger -Settings $Settings -Force | Out-Null
    Write-Host "   已註冊 $Name"
}
$Weekdays = "Monday","Tuesday","Wednesday","Thursday","Friday"
Add-JobTask "JobHunter-Collect" "collect" (New-ScheduledTaskTrigger -Weekly -DaysOfWeek $Weekdays -At 07:20)
Add-JobTask "JobHunter-Notify" "notify" (New-ScheduledTaskTrigger -Weekly -DaysOfWeek $Weekdays -At 08:30)
Add-JobTask "JobHunter-CheckExpired" "check-expired" (New-ScheduledTaskTrigger -Weekly -DaysOfWeek Sunday -At 20:00)

Write-Host "4) 離線測試"
& $Py -m pip install pytest | Out-Null
& $Py -m pytest -q

Write-Host ""
Write-Host "完成。下一步："
Write-Host "  - 編輯 .env 填 Telegram 設定，並確認 config\search_profiles.yaml 的 resume_repo 路徑"
Write-Host "  - 試跑：.venv\Scripts\python.exe main.py diagnose 104"
Write-Host "  - 試跑：.venv\Scripts\python.exe main.py collect --source 104 --keyword CIO"
