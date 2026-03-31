from __future__ import annotations

from app.features.risk.service import RiskService
from app.features.shared.repositories import CheckupRepository, PregnancyProfileRepository


class DoctorDashboardService:
    def __init__(
        self,
        profile_repository: PregnancyProfileRepository,
        checkup_repository: CheckupRepository,
        risk_service: RiskService,
    ) -> None:
        self._profile_repository = profile_repository
        self._checkup_repository = checkup_repository
        self._risk_service = risk_service

    def overview(self) -> dict:
        profiles = self._profile_repository.list_all()
        checkups = self._checkup_repository.list_all()

        return {
            "total_patients": len(profiles),
            "total_checkups": len(checkups),
            "risk_summary": self._risk_service.summarize_population(),
        }
