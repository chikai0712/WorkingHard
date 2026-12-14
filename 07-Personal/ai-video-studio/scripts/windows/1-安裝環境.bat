@echo off
chcp 65001 >nul
title AI 條條通 — Step 1 一鍵安裝 Windows 環境
echo.
echo ============================================================
echo   AI 條條通 — Step 1：一鍵安裝所有必備環境
echo   (Git / Node.js LTS / Python 3.11 / FFmpeg / Remotion / 套件)
echo ============================================================
echo.
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup-windows.ps1"
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [錯誤] 安裝過程中斷，請看上方紅色訊息。
    echo 提示：如果是第一次安裝 Python 或 Node.js，請關閉此視窗後再雙擊一次本檔案即可接續完成！
)
echo.
pause
