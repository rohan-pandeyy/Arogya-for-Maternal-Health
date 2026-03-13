from fastapi import APIRouter, HTTPException

from app.db.in_memory import checkups_store, pregnancy_profiles_store
from app.models.schemas import RiskAssessment
from app.services.risk import calculate_risk

router = APIRouter()


@router.get("/analyze/{profile_id}", response_model=RiskAssessment)
def analyze_profile_risk(profile_id: str) -> RiskAssessment:
    if profile_id not in pregnancy_profiles_store:
        raise HTTPException(status_code=404, detail="Profile not found")

    checkups = [c for c in checkups_store.values() if c.profile_id == profile_id]
    return calculate_risk(profile_id=profile_id, checkups=checkups)
