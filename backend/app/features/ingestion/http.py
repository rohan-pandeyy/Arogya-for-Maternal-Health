from fastapi import APIRouter, HTTPException

from app.features.ingestion.service import IngestionService
from app.features.shared.in_memory_repositories import (
    checkup_repository,
    ingestion_event_repository,
    profile_repository,
)
from app.models.schemas import DataIngestionRequest

router = APIRouter()
service = IngestionService(
    checkup_repository=checkup_repository,
    profile_repository=profile_repository,
    ingestion_event_repository=ingestion_event_repository,
)


@router.post("/patient-entry", status_code=202)
def ingest_patient_entry(payload: DataIngestionRequest) -> dict:
    response = service.ingest_patient_entry(payload)
    if not response:
        raise HTTPException(status_code=404, detail="Profile not found")
    return response
