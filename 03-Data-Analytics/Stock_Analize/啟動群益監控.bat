@echo off
REM Capital (SKCOM) TAIEX futures monitor only - Windows. Auto-restarts on disconnect.
REM NOTE: the one-click launcher already runs this. Do NOT run both at once (double login).
REM Keep this file ASCII only.
cd /d "%~dp0backend"
if exist ".venv\Scripts\python.exe" goto run
echo backend\.venv not found. Run the one-click launcher once first.
pause
exit /b 1

:run
.venv\Scripts\python.exe -m workers.capital
pause
