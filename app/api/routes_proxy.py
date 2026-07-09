from fastapi import APIRouter

from app.services.tinyproxy_service import start_tinyproxy, stop_tinyproxy
from app.services.health_service import check_tinyproxy_health

router = APIRouter()


@router.post("/start")
def start():
    return start_tinyproxy()


@router.post("/stop")
def stop():
    return stop_tinyproxy()


@router.get("/health")
def health():
    return check_tinyproxy_health()
