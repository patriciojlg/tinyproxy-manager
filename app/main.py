from fastapi import FastAPI

from app.api.routes_status import router as status_router
from app.api.routes_proxy import router as proxy_router
from app.api.routes_device import router as device_router

app = FastAPI(title="Phone Proxy Agent", version="0.1.0")

@app.get("/ping")
def ping():
    return {"ok": True, "message": "pong"}

app.include_router(status_router, tags=["status"])
app.include_router(proxy_router, prefix="/proxy", tags=["proxy"])
app.include_router(device_router, prefix="/device", tags=["device"])
