import os

AGENT_HOST = os.getenv("AGENT_HOST", "0.0.0.0")
AGENT_PORT = int(os.getenv("AGENT_PORT", "8090"))

AGENT_TOKEN = os.getenv("AGENT_TOKEN", "change-me")

TINYPROXY_PORT = int(os.getenv("TINYPROXY_PORT", "8888"))
HEALTH_TEST_URL = os.getenv("HEALTH_TEST_URL", "https://api.ipify.org")
HEALTH_TIMEOUT_SECONDS = int(os.getenv("HEALTH_TIMEOUT_SECONDS", "10"))
