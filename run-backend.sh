#!/usr/bin/env bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
echo "========================================================"
echo " CyberInvestigator AI - Starting Spring Boot Backend"
echo "========================================================"

cd "$SCRIPT_DIR/backend"

if ! command -v java &> /dev/null; then
    echo "[ERROR] Java is not installed or not in PATH."
    exit 1
fi

echo "[INFO] Using: $(java -version 2>&1 | head -n 1)"

if [ ! -f "target/cyberinvestigator-backend-1.0.0.jar" ]; then
    echo "[INFO] JAR not found. Building CyberInvestigator Backend..."
    mvn clean package -DskipTests
fi

echo "[INFO] Launching CyberInvestigator Backend on port 8080..."
java -jar target/cyberinvestigator-backend-1.0.0.jar
