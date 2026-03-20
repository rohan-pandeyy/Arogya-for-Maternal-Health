from datetime import datetime, timezone

from fastapi import APIRouter, Depends

from app.core.jwt import verify_jwt

router = APIRouter()


@router.get("/health")
def health_check(_: dict = Depends(verify_jwt)) -> dict:
    return {
        "status": "ok",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "service": "maternal-health-backend",
    }
