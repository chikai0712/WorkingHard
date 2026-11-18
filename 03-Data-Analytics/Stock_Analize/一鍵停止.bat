@echo off
REM Stop everything started by the one-click launcher. Keep this file ASCII only.
cd /d "%~dp0"
if not exist "backend\.venv\Scripts\python.exe" goto none
"backend\.venv\Scripts\python.exe" launcher.py stop
timeout /t 3 >nul
exit /b 0

:none
echo Python environment not found - nothing is running.
timeout /t 3 >nul
