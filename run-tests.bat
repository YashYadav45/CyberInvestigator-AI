@echo off
setlocal

echo ========================================================
echo  CyberInvestigator AI - Test Suite Runner
echo ========================================================

echo [1/2] Running Python Analysis Engine Pytest...
cd /d "%~dp0analysis-engine"
python -m pytest tests/ -v
if %ERRORLEVEL% NEQ 0 (
    echo [WARNING] Python tests failed or exited with errors.
)

echo.
echo [2/2] Running Spring Boot Backend Tests...
cd /d "%~dp0backend"
if exist "..\tools\apache-maven-3.9.9\bin\mvn.cmd" (
    call "..\tools\apache-maven-3.9.9\bin\mvn.cmd" test
) else (
    call mvn test
)

echo.
echo ========================================================
echo  Test execution completed.
echo ========================================================
pause
