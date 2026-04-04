from fastapi import APIRouter

from app.api.routes import health
from app.features.chat import http as chat
from app.features.checkups import http as checkups
from app.features.doctor_dashboard import http as doctor_dashboard
from app.features.ingestion import http as ingestion
from app.features.pregnancy_profiles import http as pregnancy_profiles
from app.features.risk import http as risk
from app.integrations.google import http as google
from app.integrations.telegram import http as telegram

api_router = APIRouter()
api_router.include_router(health.router, tags=["Health"])
api_router.include_router(chat.router, prefix="/chat", tags=["Chat"])
api_router.include_router(pregnancy_profiles.router, prefix="/pregnancy-profiles", tags=["Pregnancy Profiles"])
api_router.include_router(checkups.router, prefix="/checkups", tags=["Checkups"])
api_router.include_router(ingestion.router, prefix="/ingestion", tags=["Data Ingestion"])
api_router.include_router(risk.router, prefix="/risk", tags=["Risk Analysis"])
api_router.include_router(doctor_dashboard.router, prefix="/doctor-dashboard", tags=["Doctor Dashboard"])
api_router.include_router(google.router, prefix="/integrations/google", tags=["Google Integration"])
api_router.include_router(telegram.router, prefix="/integrations/telegram", tags=["Telegram"])
