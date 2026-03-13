from datetime import datetime, timezone
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Query

from app.db.in_memory import checkups_store, pregnancy_profiles_store
from app.models.schemas import CheckupCreate, CheckupRead

router = APIRouter()


@router.post("", response_model=CheckupRead, status_code=201)
def create_checkup(payload: CheckupCreate) -> CheckupRead:
    if payload.profile_id not in pregnancy_profiles_store:
        raise HTTPException(status_code=404, detail="Profile not found")

    checkup_id = str(uuid4())
    checkup = CheckupRead(
        id=checkup_id,
        recorded_at=datetime.now(timezone.utc),
        **payload.model_dump(),
    )
    checkups_store[checkup_id] = checkup
    return checkup


@router.get("", response_model=list[CheckupRead])
def list_checkups(profile_id: str | None = Query(default=None)) -> list[CheckupRead]:
    checkups = list(checkups_store.values())
    if profile_id:
        checkups = [c for c in checkups if c.profile_id == profile_id]
    return sorted(checkups, key=lambda c: c.recorded_at, reverse=True)
