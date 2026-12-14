# ==============================================================================
# AI 條條通 — Windows Cloudflare Tunnel + Telegram Webhook 啟動腳本 (start-tunnel-bot.ps1)
# Windows 原生 PowerShell 版本（取代 macOS 的 start-tunnel-bot.sh）
# 使用方式：npm run publish:bot
# ==============================================================================
$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8

$ProjectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
Set-Location $ProjectRoot
$env:PYTHONUTF8 = "1"
$env:PYTHONIOENCODING = "utf-8"

if (-not (Test-Path ".env.local")) {
    throw "找不到 .env.local，請先填入設定值。"
}

# Load .env.local into process environment
Get-Content ".env.local" -Encoding UTF8 | ForEach-Object {
    $line = $_.Trim()
    if (-not $line -or $line.StartsWith("#") -or -not $line.Contains("=")) { return }
    $idx = $line.IndexOf("=")
    $k = $line.Substring(0, $idx).Trim()
    $v = $line.Substring($idx + 1).Trim().Trim('"').Trim("'")
    if ($k) { [System.Environment]::SetEnvironmentVariable($k, $v, "Process") }
}

$Port = if ($env:TELEGRAM_WEBHOOK_PORT) { $env:TELEGRAM_WEBHOOK_PORT } else { "8787" }
$PythonBin = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $PythonBin)) { $PythonBin = "python" }

if (-not (Get-Command cloudflared -ErrorAction SilentlyContinue)) {
    Write-Host "[WARN] 尚未安裝 cloudflared！請執行：winget install Cloudflare.cloudflared" -ForegroundColor Yellow
    Write-Host "[TIP] 或改用免 Tunnel 模式（已內建開機自動執行）：npm run publish:bot:polling" -ForegroundColor Cyan
    exit 1
}

$BotProc = Start-Process -FilePath $PythonBin `
    -ArgumentList "-X utf8 -u scripts\publish\telegram-approval-bot.py --serve --mode webhook" `
    -WorkingDirectory $ProjectRoot `
    -NoNewWindow -PassThru

$CfProc = $null
$LogFile = [System.IO.Path]::GetTempFileName()

try {
    if ($env:CLOUDFLARE_TUNNEL_URL) {
        Write-Host "[Tunnel] 使用固定 Cloudflare Named Tunnel：$($env:CLOUDFLARE_TUNNEL_URL)" -ForegroundColor Cyan
        & $PythonBin scripts\publish\telegram-approval-bot.py --set-webhook $env:CLOUDFLARE_TUNNEL_URL
        $BotProc.WaitForExit()
    } else {
        Write-Host "[Tunnel] 啟動 Cloudflare Quick Tunnel -> http://127.0.0.1:$Port ..." -ForegroundColor Cyan
        $CfErrFile = "$LogFile.err"
        $CfProc = Start-Process -FilePath "cloudflared" `
            -ArgumentList "tunnel --url http://127.0.0.1:$Port --no-autoupdate" `
            -RedirectStandardOutput $LogFile `
            -RedirectStandardError $CfErrFile `
            -NoNewWindow -PassThru

        $TunnelUrl = ""
        for ($i = 0; $i -lt 30; $i++) {
            $combined = ""
            if (Test-Path $LogFile) { $combined += (Get-Content $LogFile -Raw -ErrorAction SilentlyContinue) }
            if (Test-Path $CfErrFile) { $combined += "`n" + (Get-Content $CfErrFile -Raw -ErrorAction SilentlyContinue) }
            if ($combined -match "https://[a-zA-Z0-9-]+\.trycloudflare\.com") {
                $TunnelUrl = $Matches[0]
                break
            }
            Start-Sleep -Seconds 1
        }

        if (-not $TunnelUrl) {
            throw "無法在 30 秒內取得 Cloudflare Tunnel 網址，請改用 npm run publish:bot:polling。"
        }

        Write-Host "[OK] Cloudflare Tunnel 已建立：$TunnelUrl" -ForegroundColor Green
        & $PythonBin scripts\publish\telegram-approval-bot.py --set-webhook $TunnelUrl
        Write-Host "[READY] 按 Ctrl+C 停止；現在即可在 Telegram 審片並自動上架 YouTube + Threads！" -ForegroundColor Green
        $BotProc.WaitForExit()
    }
} finally {
    if ($BotProc -and -not $BotProc.HasExited) { Stop-Process -Id $BotProc.Id -Force -ErrorAction SilentlyContinue }
    if ($CfProc -and -not $CfProc.HasExited) { Stop-Process -Id $CfProc.Id -Force -ErrorAction SilentlyContinue }
    Remove-Item $LogFile, "$LogFile.err" -Force -ErrorAction SilentlyContinue
}
