@echo off
setlocal enabledelayedexpansion

echo ========================================================
echo  CyberInvestigator AI - Full-Stack Local Launcher
echo ========================================================
echo.
echo [1/3] Starting Python Analysis Engine (port 8000)...
start "CyberInvestigator AI - Analysis Engine (Port 8000)" cmd /k "call "%~dp0run-analysis.bat""

echo [2/3] Starting Spring Boot Backend (port 8080)...
start "CyberInvestigator AI - Java Backend (Port 8080)" cmd /k "call "%~dp0run-backend.bat""

echo [3/3] Waiting for services to initialize...
timeout /t 5 /nobreak >nul

echo.
echo ========================================================
echo  Opening CyberInvestigator AI Web Interface...
echo  - Frontend: file:///%~dp0frontend/index.html
echo  - Backend API: http://localhost:8080/api/health
echo  - Analysis Engine: http://localhost:8000/docs
echo ========================================================
echo.

start "" "%~dp0frontend\index.html"

echo System launched successfully. Keep the terminal windows running.
pause
