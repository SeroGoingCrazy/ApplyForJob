#!/usr/bin/env bash
# Stop backend (port 8000) and frontend (port 3000).
# Usage: ./stop.sh

echo "Stopping backend (:8000)..."
lsof -ti :8000 | xargs kill 2>/dev/null && echo "  stopped." || echo "  not running."

echo "Stopping frontend (:3000)..."
lsof -ti :3000 | xargs kill 2>/dev/null && echo "  stopped." || echo "  not running."
