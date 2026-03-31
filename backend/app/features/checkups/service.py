from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from app.features.shared.repositories import CheckupRepository, PregnancyProfileRepository
from app.models.schemas import CheckupCreate, CheckupRead


class CheckupsService:
    def __init__(
        self,
        checkup_repository: CheckupRepository,
        profile_repository: PregnancyProfileRepository,
    ) -> None:
        self._checkup_repository = checkup_repository
        self._profile_repository = profile_repository

    def create_checkup(self, payload: CheckupCreate) -> CheckupRead | None:
        if not self._profile_repository.exists(payload.profile_id):
            return None

        checkup = CheckupRead(
            id=str(uuid4()),
            recorded_at=datetime.now(timezone.utc),
            **payload.model_dump(),
        )
        self._checkup_repository.create(checkup)
        return checkup

    def list_checkups(self, profile_id: str | None = None) -> list[CheckupRead]:
        if profile_id:
            checkups = self._checkup_repository.list_for_profile(profile_id)
        else:
            checkups = self._checkup_repository.list_all()

        return sorted(checkups, key=lambda item: item.recorded_at, reverse=True)
