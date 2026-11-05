@echo off
setlocal enabledelayedexpansion

echo ========================================================
echo  CyberInvestigator AI - Starting Spring Boot Backend
echo ========================================================

cd /d "%~dp0backend"

:: Locate Java executable
set "JAVA_CMD=java"
if defined JAVA_HOME (
    if exist "%JAVA_HOME%\bin\java.exe" (
        set "JAVA_CMD=%JAVA_HOME%\bin\java.exe"
    )
) else (
    if exist "C:\Program Files\Java\jdk-27\bin\java.exe" (
        set "JAVA_CMD=C:\Program Files\Java\jdk-27\bin\java.exe"
        set "JAVA_HOME=C:\Program Files\Java\jdk-27"
    )
)

echo [INFO] Using Java: %JAVA_CMD%

:: Check if JAR exists, build if missing
if not exist "target\cyberinvestigator-backend-1.0.0.jar" (
    echo [INFO] JAR not found. Building CyberInvestigator Backend...
    if exist "..\tools\apache-maven-3.9.9\bin\mvn.cmd" (
        call "..\tools\apache-maven-3.9.9\bin\mvn.cmd" clean package -DskipTests
    ) else (
        call mvn clean package -DskipTests
    )
    if %ERRORLEVEL% NEQ 0 (
        echo [ERROR] Build failed.
        pause
        exit /b 1
    )
)

echo [INFO] Launching CyberInvestigator Backend on port 8080...
"%JAVA_CMD%" -jar target\cyberinvestigator-backend-1.0.0.jar
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [WARNING] Spring Boot Backend exited with code %ERRORLEVEL%.
    echo If port 8080 is in use, you can run with: java -jar target\cyberinvestigator-backend-1.0.0.jar --server.port=8081
)
pause
