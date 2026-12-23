#!/bin/bash
# Startup script for AI-Powered Teammate Recommendation and Selection System
# Department of Information Science and Engineering, S.J.C. Institute of Technology
# Course: BIS536 – Mini Project

set -e

DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null 2>&1 && pwd )"
cd "$DIR"

# Resolve Python interpreter
if [ -f "/Users/swaroopnarayanaswamy/AI-Insight-Lab/.venv/bin/python" ]; then
    PYTHON_BIN="/Users/swaroopnarayanaswamy/AI-Insight-Lab/.venv/bin/python"
elif [ -f "$DIR/.venv/bin/python" ]; then
    PYTHON_BIN="$DIR/.venv/bin/python"
elif command -v python3 >/dev/null 2>&1; then
    PYTHON_BIN="python3"
else
    echo "Python 3 not found. Please install Python 3 or activate your virtual environment."
    exit 1
fi

export PYTHONPATH="$DIR:$PYTHONPATH"

echo "================================================================================"
echo "  AI-POWERED TEAMMATE RECOMMENDATION AND SELECTION SYSTEM"
echo "  Department of Information Science and Engineering"
echo "  S.J.C. Institute of Technology, Chikkaballapur, Karnataka"
echo "  Course: BIS536 – Mini Project"
echo "  Submitted by: Meghana BN, Nandu Shree SM, Nayana M, Poorvi N Swamy"
echo "  Guided by: Dr. Ambika L G (Associate Professor, Dept of ISE)"
echo "================================================================================"

# Initialize & Seed Database if needed
echo "[1/2] Checking database and seeding student profiles..."
"$PYTHON_BIN" -m backend.seed_data

# Launch Web Application & REST API
echo "[2/2] Launching REST API and Web Application on http://127.0.0.1:8000 ..."
echo ""
echo "-> Web UI & AI Dashboard:  http://127.0.0.1:8000"
echo "-> Student API:            http://127.0.0.1:8000/api/students"
echo "-> Project API:            http://127.0.0.1:8000/api/projects"
echo "-> Recommendation Engine:  http://127.0.0.1:8000/api/recommendations/project/1"
echo "-> Evaluation Benchmark:   http://127.0.0.1:8000/api/recommendations/evaluate"
echo ""
echo "Press Ctrl+C to stop the server."
echo "================================================================================"

exec "$PYTHON_BIN" -m uvicorn backend.api:app --host 127.0.0.1 --port 8000 --reload
