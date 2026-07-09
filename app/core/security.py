from fastapi import Header, HTTPException

from app.core.settings import AGENT_TOKEN


def require_token(authorization: str | None = Header(default=None)) -> bool:
    expected = f"Bearer {AGENT_TOKEN}"
    if authorization != expected:
        raise HTTPException(status_code=401, detail="Unauthorized")
    return True
