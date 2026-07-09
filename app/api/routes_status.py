from fastapi import APIRouter

from app.services.tinyproxy_service import get_tinyproxy_status

router = APIRouter()


@router.get("/status")
def status():
    proxy_status = get_tinyproxy_status()
    return {
        "ok": True,
        "agent": {
            "status": "running",
            "version": "0.1.0",
        },
        "tinyproxy": proxy_status,
    }
