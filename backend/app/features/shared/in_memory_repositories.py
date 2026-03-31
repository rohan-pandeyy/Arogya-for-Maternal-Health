from __future__ import annotations

from datetime import date

from app.db.in_memory import checkups_store, ingestion_events, pregnancy_profiles_store
from app.features.shared.repositories import (
    CheckupRepository,
    IngestionEventRepository,
    PregnancyProfileRepository,
)
from app.models.schemas import CheckupRead, PregnancyProfileRead


class InMemoryPregnancyProfileRepository(PregnancyProfileRepository):
    def create(self, profile: PregnancyProfileRead) -> None:
        pregnancy_profiles_store[profile.id] = profile

    def list_all(self) -> list[PregnancyProfileRead]:
        return list(pregnancy_profiles_store.values())

    def get(self, profile_id: str) -> PregnancyProfileRead | None:
        return pregnancy_profiles_store.get(profile_id)

    def exists(self, profile_id: str) -> bool:
        return profile_id in pregnancy_profiles_store

    def list_due_soon(self, today: date, days: int) -> list[PregnancyProfileRead]:
        return [
            profile
            for profile in pregnancy_profiles_store.values()
            if 0 <= (profile.expected_due_date - today).days <= days
        ]


class InMemoryCheckupRepository(CheckupRepository):
    def create(self, checkup: CheckupRead) -> None:
        checkups_store[checkup.id] = checkup

    def list_all(self) -> list[CheckupRead]:
        return list(checkups_store.values())

    def list_for_profile(self, profile_id: str) -> list[CheckupRead]:
        return [checkup for checkup in checkups_store.values() if checkup.profile_id == profile_id]


class InMemoryIngestionEventRepository(IngestionEventRepository):
    def append(self, event: dict) -> None:
        ingestion_events.append(event)


profile_repository: PregnancyProfileRepository = InMemoryPregnancyProfileRepository()
checkup_repository: CheckupRepository = InMemoryCheckupRepository()
ingestion_event_repository: IngestionEventRepository = InMemoryIngestionEventRepository()
