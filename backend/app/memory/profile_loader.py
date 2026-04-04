from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.models.db_models import UserHealthProfile

DEFAULT_PROFILE = {
    "pregnancy_stage": "",
    "weeks_pregnant": None,
    "symptoms": [],
    "medical_flags": [],
    "preferences": {},
}


def _serialize_profile(profile: UserHealthProfile | None) -> dict:
    if not profile:
        return DEFAULT_PROFILE.copy()

    return {
        "pregnancy_stage": profile.pregnancy_stage or "",
        "weeks_pregnant": profile.weeks_pregnant,
        "symptoms": list(profile.symptoms or []),
        "medical_flags": list(profile.medical_flags or []),
        "preferences": dict(profile.preferences or {}),
    }


def get_user_profile(user_id: str, db: Session | None = None) -> dict:
    try:
        user_uuid = UUID(user_id)
    except ValueError:
        return DEFAULT_PROFILE.copy()

    if db is not None:
        profile = db.execute(
            select(UserHealthProfile).where(UserHealthProfile.user_id == user_uuid)
        ).scalar_one_or_none()
        return _serialize_profile(profile)

    local_db = SessionLocal()
    try:
        profile = local_db.execute(
            select(UserHealthProfile).where(UserHealthProfile.user_id == user_uuid)
        ).scalar_one_or_none()
        return _serialize_profile(profile)
    finally:
        local_db.close()
