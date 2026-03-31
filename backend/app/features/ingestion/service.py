from __future__ import annotations

from datetime import datetime, timezone

from app.features.shared.repositories import (
    CheckupRepository,
    IngestionEventRepository,
    PregnancyProfileRepository,
)
from app.models.schemas import DataIngestionRequest


class IngestionService:
    def __init__(
        self,
        checkup_repository: CheckupRepository,
        profile_repository: PregnancyProfileRepository,
        ingestion_event_repository: IngestionEventRepository,
    ) -> None:
        self._checkup_repository = checkup_repository
        self._profile_repository = profile_repository
        self._ingestion_event_repository = ingestion_event_repository

    def ingest_patient_entry(self, payload: DataIngestionRequest) -> dict | None:
        if not self._profile_repository.exists(payload.profile_id):
            return None

        self._ingestion_event_repository.append(
            {
                "profile_id": payload.profile_id,
                "source": payload.source,
                "captured_at": payload.captured_at,
                "submitted_at": datetime.now(timezone.utc),
                "symptoms": payload.symptoms,
                "vitals": payload.vitals,
                "fetal_movements": payload.fetal_movements,
            }
        )

        if payload.vitals or payload.symptoms or payload.fetal_movements is not None:
            self._checkup_repository.create(payload.to_checkup_read())

        return {
            "status": "accepted",
            "entry_id": payload.entry_id,
            "message": "Data queued for downstream processing",
        }
