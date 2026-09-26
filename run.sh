#!/usr/bin/env bash
# ------------------------------------------------------------
# Resume Analyzer - one-command setup + run for Linux
# Usage:  ./run.sh
# ------------------------------------------------------------
set -e
cd "$(dirname "$0")"

echo "[1/3] Creating Python virtual environment (.venv)..."
python3 -m venv .venv

echo "[2/3] Installing dependencies..."
source .venv/bin/activate
pip install --quiet -r requirements.txt

echo "[3/3] Starting the app at http://localhost:5000 ..."
python app.py
