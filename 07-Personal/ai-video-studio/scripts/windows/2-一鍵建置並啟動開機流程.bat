@echo off
chcp 65001 >nul
title AI 條條通 — Step 2 一鍵建置並啟動開機自動作業流程
echo.
echo ============================================================
echo   AI 條條通 — Step 2：一鍵建置流程、健檢帳號並啟動開機常駐
echo ============================================================
echo.
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0bootstrap-windows-pipeline.ps1"
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [提示] 請先依上方指示補齊檔案或設定後，再重新雙擊本檔案即可。
)
echo.
pause
