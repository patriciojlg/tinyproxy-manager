import time

import requests

from app.core.settings import HEALTH_TEST_URL, HEALTH_TIMEOUT_SECONDS, TINYPROXY_PORT


def request_through_proxy() -> dict:
    proxy_url = f"http://127.0.0.1:{TINYPROXY_PORT}"
    proxies = {
        "http": proxy_url,
        "https": proxy_url,
    }
    started = time.monotonic()
    try:
        response = requests.get(
            HEALTH_TEST_URL,
            proxies=proxies,
            timeout=HEALTH_TIMEOUT_SECONDS,
        )
        latency_ms = int((time.monotonic() - started) * 1000)
        return {
            "ok": response.ok,
            "status_code": response.status_code,
            "latency_ms": latency_ms,
            "body": response.text.strip(),
            "error": None,
        }
    except Exception as e:
        latency_ms = int((time.monotonic() - started) * 1000)
        return {
            "ok": False,
            "status_code": None,
            "latency_ms": latency_ms,
            "body": None,
            "error": str(e),
        }
