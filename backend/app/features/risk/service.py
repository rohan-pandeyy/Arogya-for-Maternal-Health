from __future__ import annotations

from app.features.shared.repositories import CheckupRepository, PregnancyProfileRepository
from app.models.schemas import CheckupRead, RiskAssessment
from app.services.risk import (
    DomainCheckup,
    DomainRiskAssessment,
    DomainVitals,
    calculate_risk,
    summarize_population_risk,
)


class RiskService:
    def __init__(
        self,
        checkup_repository: CheckupRepository,
        profile_repository: PregnancyProfileRepository,
    ) -> None:
        self._checkup_repository = checkup_repository
        self._profile_repository = profile_repository

    def profile_exists(self, profile_id: str) -> bool:
        return self._profile_repository.exists(profile_id)

    def analyze_profile(self, profile_id: str) -> RiskAssessment:
        checkups = self._checkup_repository.list_for_profile(profile_id)
        domain_result = calculate_risk(
            profile_id=profile_id,
            checkups=[self._to_domain_checkup(item) for item in checkups],
        )
        return self._to_schema_assessment(domain_result)

    def summarize_population(self) -> dict:
        profiles = self._profile_repository.list_all()
        checkups = self._checkup_repository.list_all()
        return summarize_population_risk(
            profile_ids=[profile.id for profile in profiles],
            checkups=[self._to_domain_checkup(item) for item in checkups],
        )

    @staticmethod
    def _to_domain_checkup(checkup: CheckupRead) -> DomainCheckup:
        domain_vitals = None
        if checkup.vitals:
            domain_vitals = DomainVitals(
                systolic_bp=checkup.vitals.systolic_bp,
                diastolic_bp=checkup.vitals.diastolic_bp,
            )

        return DomainCheckup(
            profile_id=checkup.profile_id,
            recorded_at=checkup.recorded_at,
            symptoms=checkup.symptoms,
            fetal_movements=checkup.fetal_movements,
            vitals=domain_vitals,
        )

    @staticmethod
    def _to_schema_assessment(assessment: DomainRiskAssessment) -> RiskAssessment:
        return RiskAssessment(
            profile_id=assessment.profile_id,
            risk_score=assessment.risk_score,
            risk_level=assessment.risk_level,
            reasons=assessment.reasons,
            recommendations=assessment.recommendations,
        )
