# ==============================================================================
# AI 條條通 — Windows 一鍵環境安裝腳本 (setup-windows.ps1)
# 自動安裝：Git、Node.js LTS、Python 3.11、FFmpeg、Google Chrome、Cloudflared
# 並自動刷新 PATH、建立 Python .venv 套件、安裝 Remotion / Node 依賴與型別檢查。
#
# 使用方式：
#   直接雙擊 scripts\windows\1-安裝環境.bat
#   或在專案目錄執行：npm run win:setup
# ==============================================================================
$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8

$ProjectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
Set-Location $ProjectRoot

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  AI 條條通 — Windows 一鍵環境安裝 (Step 1 / 2)" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "專案目錄：$ProjectRoot`n" -ForegroundColor Gray

function Refresh-SessionPath {
    $machinePath = [System.Environment]::GetEnvironmentVariable("Path", "Machine")
    $userPath = [System.Environment]::GetEnvironmentVariable("Path", "User")
    $extraDirs = @(
        "$env:ProgramFiles\nodejs",
        "$env:ProgramFiles\Git\cmd",
        "$env:LOCALAPPDATA\Programs\Python\Python311",
        "$env:LOCALAPPDATA\Programs\Python\Python311\Scripts",
        "$env:ProgramFiles\Python311",
        "$env:ProgramFiles\Python311\Scripts",
        "$env:LOCALAPPDATA\Microsoft\WinGet\Links",
        "$env:ProgramFiles\cloudflared"
    )
    $parts = @()
    foreach ($chunk in @($machinePath, $userPath, ($extraDirs -join ";"))) {
        if ($chunk) {
            foreach ($p in ($chunk -split ";")) {
                if ($p -and (Test-Path $p) -and ($parts -notcontains $p)) {
                    $parts += $p
                }
            }
        }
    }
    $env:Path = ($parts -join ";")
}

function Has-ChromeOrEdge {
    $paths = @(
        "$env:ProgramFiles\Google\Chrome\Application\chrome.exe",
        "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe",
        "$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe",
        "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe",
        "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe"
    )
    foreach ($p in $paths) {
        if ($p -and (Test-Path $p)) { return $true }
    }
    return $false
}

function Ensure-WingetTool {
    param(
        [string]$CheckCmd,
        [string]$WingetId,
        [string]$Label,
        [switch]$Optional
    )
    Refresh-SessionPath
    if (Get-Command $CheckCmd -ErrorAction SilentlyContinue) {
        Write-Host "[OK] 已安裝 $Label" -ForegroundColor Green
        return
    }
    if (-not (Get-Command winget -ErrorAction SilentlyContinue)) {
        if ($Optional) {
            Write-Host "[SKIP] 找不到 winget，略過選配工具 $Label" -ForegroundColor Yellow
            return
        }
        throw "找不到 winget！請先從 Microsoft Store 安裝「應用程式安裝程式 (App Installer)」，或手動安裝 $Label ($WingetId)。"
    }
    Write-Host "[安裝中] 透過 winget 安裝 $Label ($WingetId)..." -ForegroundColor Yellow
    winget install --id $WingetId --exact --accept-source-agreements --accept-package-agreements --silent
    if ($LASTEXITCODE -ne 0 -and -not $Optional) {
        Write-Host "[重試] 以互動模式安裝 $Label..." -ForegroundColor Yellow
        winget install --id $WingetId --exact --accept-source-agreements --accept-package-agreements
    }
    Refresh-SessionPath
    if (Get-Command $CheckCmd -ErrorAction SilentlyContinue) {
        Write-Host "[OK] $Label 安裝並載入 PATH 成功" -ForegroundColor Green
    } elseif ($Optional) {
        Write-Host "[WARN] $Label 尚未出現在目前視窗 PATH（重開終端機後會生效，不影響主流程）" -ForegroundColor Yellow
    } else {
        Write-Host "[WARN] $Label 已安裝，若稍後找不到指令請重開一次視窗再點一次本腳本。" -ForegroundColor Yellow
    }
}

Write-Host "[1/5] 檢查並安裝系統必備軟體..." -ForegroundColor Cyan
Ensure-WingetTool -CheckCmd "git" -WingetId "Git.Git" -Label "Git"
Ensure-WingetTool -CheckCmd "node" -WingetId "OpenJS.NodeJS.LTS" -Label "Node.js LTS"
Ensure-WingetTool -CheckCmd "python" -WingetId "Python.Python.3.11" -Label "Python 3.11"
Ensure-WingetTool -CheckCmd "ffmpeg" -WingetId "Gyan.FFmpeg" -Label "FFmpeg"
Ensure-WingetTool -CheckCmd "cloudflared" -WingetId "Cloudflare.cloudflared" -Label "Cloudflare Tunnel (選配)" -Optional

if (-not (Has-ChromeOrEdge)) {
    Ensure-WingetTool -CheckCmd "chrome" -WingetId "Google.Chrome" -Label "Google Chrome" -Optional
} else {
    Write-Host "[OK] 已偵測到 Chrome / Edge 瀏覽器" -ForegroundColor Green
}

Refresh-SessionPath

Write-Host "`n[2/5] 建立 Python 虛擬環境 (.venv) 並安裝必要套件..." -ForegroundColor Cyan
$VenvPy = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $VenvPy)) {
    # Native commands don't throw in PowerShell, so check the result instead of try/catch
    if (Get-Command py -ErrorAction SilentlyContinue) {
        & py -3.11 -m venv .venv
    }
    if (-not (Test-Path $VenvPy)) {
        & python -m venv .venv
    }
}
if (-not (Test-Path $VenvPy)) {
    throw "無法建立 .venv\Scripts\python.exe！請關閉此視窗重新雙擊 1-安裝環境.bat 以載入剛裝好的 Python PATH。"
}

$env:PYTHONUTF8 = "1"
$env:PYTHONIOENCODING = "utf-8"
& $VenvPy -m pip install --upgrade pip
& $VenvPy -m pip install google-api-python-client google-auth-oauthlib edge-tts soundfile numpy zhconv
if ($LASTEXITCODE -ne 0) {
    throw "pip 套件安裝失敗，請確認網路連線後重新雙擊 1-安裝環境.bat。"
}
Write-Host "[OK] Python 虛擬環境與套件安裝完成" -ForegroundColor Green

Write-Host "`n[3/5] 安裝 Node.js / Remotion 影片渲染套件..." -ForegroundColor Cyan
if (-not (Get-Command npm -ErrorAction SilentlyContinue)) {
    throw "找不到 npm！請關閉此視窗重新雙擊 1-安裝環境.bat 以載入剛裝好的 Node.js PATH。"
}
& npm install
if ($LASTEXITCODE -ne 0) {
    throw "npm install 失敗，請確認網路連線後重試。"
}
Write-Host "[OK] Node.js / Remotion 依賴安裝完成" -ForegroundColor Green

Write-Host "`n[4/5] 驗證 Remotion TypeScript 專案編譯..." -ForegroundColor Cyan
& npm run typecheck
if ($LASTEXITCODE -ne 0) {
    throw "TypeScript 檢查失敗！"
}
Write-Host "[OK] TypeScript 與影片範本檢查通過" -ForegroundColor Green

# Transition SFX used by every episode (public\sfx\*.mp3); regenerate if they were not copied over
$SfxMissing = @(@("whoosh", "ding", "pop", "bumper") | Where-Object { -not (Test-Path (Join-Path $ProjectRoot "public\sfx\$_.mp3")) })
if ($SfxMissing.Count -gt 0) {
    if (Get-Command ffmpeg -ErrorAction SilentlyContinue) {
        Write-Host "[補檔] 缺少轉場音效 ($($SfxMissing -join ', '))，自動重新產生..." -ForegroundColor Yellow
        & $VenvPy scripts\generate-sfx.py
    } else {
        Write-Host "[WARN] 缺少轉場音效 public\sfx\*.mp3，請重開視窗後執行：npm run sfx:gen" -ForegroundColor Yellow
    }
} else {
    Write-Host "[OK] 轉場音效 public\sfx\*.mp3 已就緒" -ForegroundColor Green
}

Write-Host "`n[5/5] 環境健康總覽..." -ForegroundColor Cyan
Write-Host ("  - Node.js : " + (& node -v)) -ForegroundColor White
Write-Host ("  - Python  : " + (& $VenvPy --version)) -ForegroundColor White
if (Get-Command ffmpeg -ErrorAction SilentlyContinue) {
    $ffFirst = (& ffmpeg -version | Select-Object -First 1)
    Write-Host ("  - FFmpeg  : " + $ffFirst) -ForegroundColor White
} else {
    Write-Host "  - FFmpeg  : 剛安裝完畢，重開視窗後即會自動出現在 PATH" -ForegroundColor Yellow
}

$AgentApi = $null
foreach ($cand in @(
    "$env:USERPROFILE\.gemini\antigravity\bin\agentapi.exe",
    "$env:LOCALAPPDATA\Programs\Antigravity\resources\app\bin\agentapi.exe"
)) {
    if (Test-Path $cand) { $AgentApi = $cand; break }
}
if ($AgentApi) {
    Write-Host "  - Antigravity CLI : 已偵測到 ($AgentApi)" -ForegroundColor Green
} else {
    Write-Host "  - Antigravity CLI : 尚未偵測到（若要手機一鍵自動產片，請在 Windows 安裝並登入 Antigravity）" -ForegroundColor Yellow
}

Write-Host "`n============================================================" -ForegroundColor Green
Write-Host "  Step 1 環境安裝全部完成！" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Green
Write-Host "接下來只要做 2 件事：" -ForegroundColor White
Write-Host "  1) 將 Mac 的以下 4 個私密檔案複製到 Windows 同位置：" -ForegroundColor White
Write-Host "     - .env.local" -ForegroundColor Cyan
Write-Host "     - .auth\google-client-secret.json" -ForegroundColor Cyan
Write-Host "     - .auth\google-drive-token.json" -ForegroundColor Cyan
Write-Host "     - .auth\google-youtube-token.json" -ForegroundColor Cyan
Write-Host "  2) 雙擊 scripts\windows\2-一鍵建置並啟動開機流程.bat（或執行 npm run win:deploy）" -ForegroundColor White
