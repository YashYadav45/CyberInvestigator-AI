#!/usr/bin/env bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
echo "========================================================"
echo " CyberInvestigator AI - Test Suite Runner"
echo "========================================================"

echo "[1/2] Running Python Analysis Engine Pytest..."
cd "$SCRIPT_DIR/analysis-engine"
python3 -m pytest tests/ -v || python -m pytest tests/ -v

echo ""
echo "[2/2] Running Spring Boot Backend Tests..."
cd "$SCRIPT_DIR/backend"
mvn test

echo ""
echo "========================================================"
echo " All tests executed successfully!"
echo "========================================================"
