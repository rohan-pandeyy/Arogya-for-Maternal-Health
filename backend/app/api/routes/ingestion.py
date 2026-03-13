from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException

from app.db.in_memory import checkups_store, ingestion_events, pregnancy_profiles_store
from app.models.schemas import DataIngestionRequest

router = APIRouter()


@router.post("/patient-entry", status_code=202)
def ingest_patient_entry(payload: DataIngestionRequest) -> dict:
    if payload.profile_id not in pregnancy_profiles_store:
        raise HTTPException(status_code=404, detail="Profile not found")

    ingestion_events.append(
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
        checkups_store[payload.entry_id] = payload.to_checkup_read()

    return {
        "status": "accepted",
        "entry_id": payload.entry_id,
        "message": "Data queued for downstream processing",
    }
