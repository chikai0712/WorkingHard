@echo off
setlocal
title Stock_Analize
REM Stock_Analize one-click start (Windows). Double-click to run.
REM Keep this file ASCII only: cmd.exe misreads UTF-8 Chinese in .bat files.
REM All messages are printed by launcher.py instead.
cd /d "%~dp0"

set "VPY=backend\.venv\Scripts\python.exe"
if exist "%VPY%" goto run

echo [setup] Creating Python environment (backend\.venv) ...
set "PYCMD="
py -3.12 -c "import sys" >nul 2>&1 && set "PYCMD=py -3.12"
if not defined PYCMD py -3.13 -c "import sys" >nul 2>&1 && set "PYCMD=py -3.13"
if not defined PYCMD py -3.11 -c "import sys" >nul 2>&1 && set "PYCMD=py -3.11"
if defined PYCMD goto mkvenv
echo [error] Python 3.11-3.13 (64-bit) not found.
echo         Run in PowerShell:  winget install Python.Python.3.12
pause
exit /b 1

:mkvenv
%PYCMD% -m venv backend\.venv
if not errorlevel 1 goto run
echo [error] Failed to create backend\.venv
pause
exit /b 1

:run
"%VPY%" launcher.py %*
if errorlevel 1 pause
endlocal
