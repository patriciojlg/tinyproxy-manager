from fastapi import APIRouter

from app.services.device_service import airplane_restart

router = APIRouter()


@router.post("/airplane-restart")
def airplane_restart_route():
    return airplane_restart(seconds=10)
