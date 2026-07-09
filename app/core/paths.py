from pathlib import Path

BASE_DIR = Path("/data/local/proxy-agent")
RUNTIME_DIR = BASE_DIR / "runtime"

TINYPROXY_DIR = RUNTIME_DIR / "tinyproxy"
TINYPROXY_BIN = TINYPROXY_DIR / "bin" / "tinyproxy"
TINYPROXY_CONF = TINYPROXY_DIR / "conf" / "tinyproxy.conf"
TINYPROXY_PID = TINYPROXY_DIR / "run" / "tinyproxy.pid"
TINYPROXY_LOG = TINYPROXY_DIR / "logs" / "tinyproxy.log"

AGENT_DIR = RUNTIME_DIR / "agent"
AGENT_PID = AGENT_DIR / "agent.pid"
AGENT_LOG = AGENT_DIR / "agent.log"
