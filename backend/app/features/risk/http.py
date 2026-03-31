from fastapi import APIRouter, HTTPException

from app.features.risk.service import RiskService
from app.features.shared.in_memory_repositories import checkup_repository, profile_repository
from app.models.schemas import RiskAssessment

router = APIRouter()
service = RiskService(checkup_repository=checkup_repository, profile_repository=profile_repository)


@router.get("/analyze/{profile_id}", response_model=RiskAssessment)
def analyze_profile_risk(profile_id: str) -> RiskAssessment:
    if not service.profile_exists(profile_id):
        raise HTTPException(status_code=404, detail="Profile not found")

    return service.analyze_profile(profile_id=profile_id)
