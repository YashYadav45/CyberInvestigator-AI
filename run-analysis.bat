@echo off
setlocal enabledelayedexpansion

echo ========================================================
echo  CyberInvestigator AI - Starting Python Analysis Engine
echo ========================================================

cd /d "%~dp0analysis-engine"

where python >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Python is not installed or not found in system PATH.
    echo Please install Python 3.14+ or add it to your PATH.
    pause
    exit /b 1
)

echo [INFO] Python version:
python --version

echo [INFO] Starting FastAPI Analysis Engine at http://localhost:8000 ...
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Analysis Engine stopped unexpectedly with error code %ERRORLEVEL%.
)
pause
