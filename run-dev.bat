@echo off
setlocal

echo ========================================================
echo  CyberInvestigator AI - Full-Stack Local Launcher
echo ========================================================
echo.
echo [1/3] Starting Python Analysis Engine (Port 8000)...
start "CyberInvestigator AI - Analysis Engine (Port 8000)" "%~dp0run-analysis.bat"

echo [2/3] Starting Spring Boot Backend (Port 8080)...
start "CyberInvestigator AI - Java Backend (Port 8080)" "%~dp0run-backend.bat"

echo [3/3] Waiting for backend services to initialize...
ping -n 6 127.0.0.1 >nul

echo.
echo ========================================================
echo  Opening CyberInvestigator AI Web Interface in browser...
echo  - Frontend: %~dp0frontend\index.html
echo  - Backend API: http://localhost:8080/api/health
echo  - Analysis Engine: http://localhost:8000/docs
echo ========================================================
echo.

start "" "%~dp0frontend\index.html"

echo Launch complete! Keep the terminal windows running while investigating.
echo Press any key to exit this launcher window (services will stay running).
pause
