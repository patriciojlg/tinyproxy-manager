#!/bin/bash

BASE_DIR="$(cd "$(dirname "$0")/.." && pwd)"
PID_FILE="$BASE_DIR/runtime/agent/agent.pid"

if [ -f "$PID_FILE" ]; then
    PID=$(cat "$PID_FILE")
    if kill -0 "$PID" 2>/dev/null; then
        echo "Stopping agent (PID: $PID)..."
        kill "$PID"
        rm -f "$PID_FILE"
        echo "Agent stopped."
    else
        echo "Agent is not running (stale PID file)."
        rm -f "$PID_FILE"
    fi
else
    echo "Agent is not running."
fi
