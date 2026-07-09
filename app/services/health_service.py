from app.services.tinyproxy_service import get_tinyproxy_status
from app.utils.net import request_through_proxy


def check_tinyproxy_health() -> dict:
    status = get_tinyproxy_status()
    if not status["running"]:
        return {
            "ok": False,
            "status": "unhealthy",
            "process_running": False,
            "proxy_request_ok": False,
            "tinyproxy": status,
            "error": "Tinyproxy is not running",
        }

    proxy_check = request_through_proxy()

    return {
        "ok": proxy_check["ok"],
        "status": "healthy" if proxy_check["ok"] else "unhealthy",
        "process_running": True,
        "proxy_request_ok": proxy_check["ok"],
        "latency_ms": proxy_check["latency_ms"],
        "exit_ip": proxy_check["body"] if proxy_check["ok"] else None,
        "http_status": proxy_check["status_code"],
        "tinyproxy": status,
        "error": proxy_check["error"],
    }
