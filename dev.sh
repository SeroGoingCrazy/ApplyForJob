#!/usr/bin/env bash
# Start backend (FastAPI) and frontend (Next.js) together.
# Usage: ./dev.sh

set -e
trap 'kill 0' EXIT

cd "$(dirname "$0")"

echo "Starting backend on :8000 ..."
source .venv/bin/activate
PYTHONPATH=src:. uvicorn backend.server:app --host 0.0.0.0 --port 8000 --reload &

echo "Starting frontend on :3000 ..."
cd frontend && npm run dev &

wait
