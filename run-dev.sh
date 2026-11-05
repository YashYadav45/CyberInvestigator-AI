#!/usr/bin/env bash

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
echo "========================================================"
echo " CyberInvestigator AI - Full-Stack Local Launcher"
echo "========================================================"

echo "[1/3] Starting Python Analysis Engine..."
(cd "$SCRIPT_DIR/analysis-engine" && python3 -m uvicorn main:app --host 0.0.0.0 --port 8000) &
ANALYSIS_PID=$!

echo "[2/3] Starting Spring Boot Backend..."
(cd "$SCRIPT_DIR/backend" && java -jar target/cyberinvestigator-backend-1.0.0.jar) &
BACKEND_PID=$!

echo "[3/3] Waiting for services to initialize..."
sleep 5

echo ""
echo "========================================================"
echo " CyberInvestigator AI Services Live:"
echo " - Frontend: file://$SCRIPT_DIR/frontend/index.html"
echo " - Backend API: http://localhost:8080/api/health"
echo " - Analysis Engine: http://localhost:8000/docs"
echo "========================================================"
echo "Press Ctrl+C to stop all services."

trap "kill $ANALYSIS_PID $BACKEND_PID 2>/dev/null; exit 0" SIGINT SIGTERM

wait
