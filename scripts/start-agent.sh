#!/bin/bash

BASE_DIR="$(cd "$(dirname "$0")/.." && pwd)"

cd "$BASE_DIR" || exit 1

mkdir -p runtime/agent
mkdir -p runtime/tinyproxy/run
mkdir -p runtime/tinyproxy/logs

# Cargar variables desde .env si existe
if [ -f "$BASE_DIR/.env" ]; then
    set -a
    source "$BASE_DIR/.env"
    set +a
fi

# Defaults si no están definidas
export AGENT_HOST="${AGENT_HOST:-0.0.0.0}"
export AGENT_PORT="${AGENT_PORT:-8090}"
export TINYPROXY_PORT="${TINYPROXY_PORT:-8888}"

if [ -z "${AGENT_TOKEN:-}" ]; then
    echo "❌ AGENT_TOKEN no está definido. Crea un archivo .env basado en .env.example"
    exit 1
fi

source venv/bin/activate

nohup uvicorn app.main:app \
    --host "$AGENT_HOST" \
    --port "$AGENT_PORT" \
    > runtime/agent/agent.log 2>&1 &

AGENT_PID=$!
echo $AGENT_PID > runtime/agent/agent.pid

echo "Agent started with PID $AGENT_PID"
echo "Logs: $BASE_DIR/runtime/agent/agent.log"
