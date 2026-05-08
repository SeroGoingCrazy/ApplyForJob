#!/usr/bin/env bash
# Stop backend (port 8000) and frontend (port 3000).
# Works on Linux/macOS and Windows Git Bash.
# Usage: ./stop.sh

stop_port() {
    local port=$1
    local label=$2
    echo "Stopping ${label} (:${port})..."

    if command -v lsof >/dev/null 2>&1; then
        # Linux / macOS
        local pids
        pids=$(lsof -ti :"$port" 2>/dev/null)
        if [ -n "$pids" ]; then
            echo "$pids" | xargs kill -9 2>/dev/null && echo "  stopped (PIDs: $pids)."
        else
            echo "  not running."
        fi
    else
        # Windows Git Bash: use netstat + taskkill
        local pids
        pids=$(netstat -ano | grep -E "LISTENING" | grep -E ":${port}\b" | awk '{print $NF}' | sort -u)
        if [ -n "$pids" ]; then
            for pid in $pids; do
                taskkill //F //PID "$pid" >/dev/null 2>&1 \
                    && echo "  killed PID $pid." \
                    || echo "  failed to kill PID $pid."
            done
        else
            echo "  not running."
        fi
    fi
}

cd "$(dirname "$0")"
stop_port 8000 "backend"
stop_port 3000 "frontend"
