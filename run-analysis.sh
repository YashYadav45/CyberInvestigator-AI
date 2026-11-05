#!/usr/bin/env bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
echo "========================================================"
echo " CyberInvestigator AI - Starting Python Analysis Engine"
echo "========================================================"

cd "$SCRIPT_DIR/analysis-engine"

if ! command -v python3 &> /dev/null && ! command -v python &> /dev/null; then
    echo "[ERROR] Python is not installed or not in PATH."
    exit 1
fi

PYTHON_CMD="python3"
if ! command -v python3 &> /dev/null; then
    PYTHON_CMD="python"
fi

echo "[INFO] Using: $($PYTHON_CMD --version)"
echo "[INFO] Starting FastAPI Analysis Engine at http://localhost:8000 ..."
$PYTHON_CMD -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
