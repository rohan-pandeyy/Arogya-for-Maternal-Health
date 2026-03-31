from fastapi import APIRouter

from app.features.doctor_dashboard.service import DoctorDashboardService
from app.features.risk.service import RiskService
from app.features.shared.in_memory_repositories import checkup_repository, profile_repository

router = APIRouter()
risk_service = RiskService(checkup_repository=checkup_repository, profile_repository=profile_repository)
service = DoctorDashboardService(
    profile_repository=profile_repository,
    checkup_repository=checkup_repository,
    risk_service=risk_service,
)


@router.get("/overview")
def dashboard_overview() -> dict:
    return service.overview()
