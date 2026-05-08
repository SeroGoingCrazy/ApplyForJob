#!/usr/bin/env bash
# Start backend (FastAPI) and frontend (Next.js) together.
# Works on Linux/macOS and Windows Git Bash.
# Usage: ./dev.sh

set -e
trap 'kill 0' EXIT

cd "$(dirname "$0")"

# Detect venv layout (Windows uses Scripts/, Unix uses bin/)
if [ -f ".venv/Scripts/activate" ]; then
    source .venv/Scripts/activate
    PYSEP=";"
elif [ -f ".venv/bin/activate" ]; then
    source .venv/bin/activate
    PYSEP=":"
else
    echo "ERROR: .venv not found. Create it first: python -m venv .venv" >&2
    exit 1
fi

echo "Starting backend on :8000 ..."
PYTHONPATH="src${PYSEP}." uvicorn backend.server:app --host 0.0.0.0 --port 8000 --reload &

echo "Starting frontend on :3000 ..."
(cd frontend && npm run dev) &

wait
