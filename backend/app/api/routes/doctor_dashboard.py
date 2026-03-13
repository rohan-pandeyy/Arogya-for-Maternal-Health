from fastapi import APIRouter

from app.db.in_memory import checkups_store, pregnancy_profiles_store
from app.services.risk import summarize_population_risk

router = APIRouter()


@router.get("/overview")
def dashboard_overview() -> dict:
    profiles = list(pregnancy_profiles_store.values())
    checkups = list(checkups_store.values())

    return {
        "total_patients": len(profiles),
        "total_checkups": len(checkups),
        "risk_summary": summarize_population_risk(profiles=profiles, checkups=checkups),
    }
