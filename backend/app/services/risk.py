from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class DomainVitals:
    systolic_bp: int | None = None
    diastolic_bp: int | None = None


@dataclass(frozen=True)
class DomainCheckup:
    profile_id: str
    recorded_at: datetime
    symptoms: list[str]
    fetal_movements: int | None = None
    vitals: DomainVitals | None = None


@dataclass(frozen=True)
class DomainRiskAssessment:
    profile_id: str
    risk_score: int
    risk_level: str
    reasons: list[str]
    recommendations: list[str]


def calculate_risk(profile_id: str, checkups: list[DomainCheckup]) -> DomainRiskAssessment:
    score = 0
    reasons: list[str] = []

    if not checkups:
        return DomainRiskAssessment(
            profile_id=profile_id,
            risk_score=10,
            risk_level="low",
            reasons=["No recent checkups available"],
            recommendations=["Record at least one weekly checkup"],
        )

    latest = sorted(checkups, key=lambda c: c.recorded_at, reverse=True)[0]

    if latest.vitals and latest.vitals.systolic_bp and latest.vitals.diastolic_bp:
        if latest.vitals.systolic_bp >= 140 or latest.vitals.diastolic_bp >= 90:
            score += 45
            reasons.append("Elevated blood pressure")

    if latest.fetal_movements is not None and latest.fetal_movements < 10:
        score += 30
        reasons.append("Reduced fetal movement")

    red_flag_symptoms = {"blurred vision", "severe headache", "vaginal bleeding", "swelling"}
    symptom_hits = red_flag_symptoms.intersection({s.lower() for s in latest.symptoms})
    if symptom_hits:
        score += min(25, len(symptom_hits) * 10)
        reasons.append("Red-flag symptoms reported")

    if score >= 70:
        level = "high"
        recommendations = [
            "Immediate review by a doctor",
            "Refer to nearest emergency obstetric unit",
        ]
    elif score >= 40:
        level = "medium"
        recommendations = [
            "Schedule follow-up within 24-48 hours",
            "Increase monitoring frequency",
        ]
    else:
        level = "low"
        recommendations = [
            "Continue routine monitoring",
            "Maintain regular antenatal checkups",
        ]

    return DomainRiskAssessment(
        profile_id=profile_id,
        risk_score=min(score, 100),
        risk_level=level,
        reasons=reasons or ["No major risk markers in latest checkup"],
        recommendations=recommendations,
    )


def summarize_population_risk(profile_ids: list[str], checkups: list[DomainCheckup]) -> dict[str, int]:
    grouped: dict[str, list[DomainCheckup]] = {}
    for checkup in checkups:
        grouped.setdefault(checkup.profile_id, []).append(checkup)

    counts = {"high": 0, "medium": 0, "low": 0}
    for profile_id in profile_ids:
        assessment = calculate_risk(profile_id, grouped.get(profile_id, []))
        counts[assessment.risk_level] += 1

    return counts
