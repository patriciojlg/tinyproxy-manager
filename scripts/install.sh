#!/system/bin/sh

BASE_DIR="/data/local/proxy-agent"

mkdir -p "$BASE_DIR/runtime/agent"
mkdir -p "$BASE_DIR/runtime/tinyproxy/bin"
mkdir -p "$BASE_DIR/runtime/tinyproxy/conf"
mkdir -p "$BASE_DIR/runtime/tinyproxy/run"
mkdir -p "$BASE_DIR/runtime/tinyproxy/logs"

chmod +x "$BASE_DIR/scripts/start-agent.sh"
chmod +x "$BASE_DIR/scripts/stop-agent.sh"

if [ -f "$BASE_DIR/runtime/tinyproxy/bin/tinyproxy" ]; then
    chmod +x "$BASE_DIR/runtime/tinyproxy/bin/tinyproxy"
fi
