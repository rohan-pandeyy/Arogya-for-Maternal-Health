from __future__ import annotations

from datetime import date, datetime, timezone
from uuid import uuid4

from app.features.shared.repositories import PregnancyProfileRepository
from app.models.schemas import PregnancyProfileCreate, PregnancyProfileRead


class PregnancyProfilesService:
    def __init__(self, repository: PregnancyProfileRepository) -> None:
        self._repository = repository

    def create_profile(self, payload: PregnancyProfileCreate) -> PregnancyProfileRead:
        profile = PregnancyProfileRead(
            id=str(uuid4()),
            created_at=datetime.now(timezone.utc),
            **payload.model_dump(),
        )
        self._repository.create(profile)
        return profile

    def list_profiles(self) -> list[PregnancyProfileRead]:
        return self._repository.list_all()

    def get_profile(self, profile_id: str) -> PregnancyProfileRead | None:
        return self._repository.get(profile_id)

    def list_due_soon_profiles(self, days: int) -> list[PregnancyProfileRead]:
        return self._repository.list_due_soon(today=date.today(), days=days)
