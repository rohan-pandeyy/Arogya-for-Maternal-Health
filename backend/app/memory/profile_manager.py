from __future__ import annotations

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.models.db_models import UserHealthProfile


def _merge_unique(existing: list[str] | None, incoming: list[str]) -> list[str]:
    merged = list(existing or [])
    seen = {item.lower(): item for item in merged if isinstance(item, str)}

    for value in incoming:
        normalized = value.strip()
        if not normalized:
            continue
        key = normalized.lower()
        if key not in seen:
            merged.append(normalized)
            seen[key] = normalized

    return merged


def update_user_profile(user_id: str, updates: dict, db: Session | None = None) -> None:
    if not updates:
        return

    try:
        user_uuid = UUID(user_id)
    except ValueError:
        return

    owns_session = db is None
    session = db or SessionLocal()

    try:
        profile = session.execute(
            select(UserHealthProfile).where(UserHealthProfile.user_id == user_uuid)
        ).scalar_one_or_none()

        if not profile:
            profile = UserHealthProfile(id=uuid4(), user_id=user_uuid)
            session.add(profile)
            session.flush()

        stage = updates.get("pregnancy_stage")
        if isinstance(stage, str) and stage.strip():
            profile.pregnancy_stage = stage.strip()

        weeks = updates.get("weeks_pregnant")
        if isinstance(weeks, int):
            profile.weeks_pregnant = weeks

        symptoms = updates.get("symptoms")
        if isinstance(symptoms, list):
            profile.symptoms = _merge_unique(profile.symptoms, [s for s in symptoms if isinstance(s, str)])

        flags = updates.get("medical_flags")
        if isinstance(flags, list):
            profile.medical_flags = _merge_unique(
                profile.medical_flags,
                [f for f in flags if isinstance(f, str)],
            )

        preferences = updates.get("preferences")
        if isinstance(preferences, dict):
            merged_preferences = dict(profile.preferences or {})
            for key, value in preferences.items():
                if value is not None:
                    merged_preferences[key] = value
            profile.preferences = merged_preferences

        profile.updated_at = datetime.utcnow()

        if owns_session:
            session.commit()
    finally:
        if owns_session:
            session.close()
