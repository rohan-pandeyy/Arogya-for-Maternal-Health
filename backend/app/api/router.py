from fastapi import APIRouter

from app.api.routes import (
    chat,
    checkups,
    doctor_dashboard,
    health,
    ingestion,
    pregnancy_profiles,
    risk,
)

api_router = APIRouter()
api_router.include_router(health.router, tags=["Health"])
api_router.include_router(chat.router, prefix="/chat", tags=["Chat"])
api_router.include_router(pregnancy_profiles.router, prefix="/pregnancy-profiles", tags=["Pregnancy Profiles"])
api_router.include_router(checkups.router, prefix="/checkups", tags=["Checkups"])
api_router.include_router(ingestion.router, prefix="/ingestion", tags=["Data Ingestion"])
api_router.include_router(risk.router, prefix="/risk", tags=["Risk Analysis"])
api_router.include_router(doctor_dashboard.router, prefix="/doctor-dashboard", tags=["Doctor Dashboard"])
