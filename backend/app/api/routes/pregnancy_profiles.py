from datetime import date, datetime, timezone
from uuid import uuid4

from fastapi import APIRouter, HTTPException

from app.db.in_memory import pregnancy_profiles_store
from app.models.schemas import PregnancyProfileCreate, PregnancyProfileRead

router = APIRouter()


@router.post("", response_model=PregnancyProfileRead, status_code=201)
def create_profile(payload: PregnancyProfileCreate) -> PregnancyProfileRead:
    profile_id = str(uuid4())
    profile = PregnancyProfileRead(
        id=profile_id,
        created_at=datetime.now(timezone.utc),
        **payload.model_dump(),
    )
    pregnancy_profiles_store[profile_id] = profile
    return profile


@router.get("", response_model=list[PregnancyProfileRead])
def list_profiles() -> list[PregnancyProfileRead]:
    return list(pregnancy_profiles_store.values())


@router.get("/{profile_id}", response_model=PregnancyProfileRead)
def get_profile(profile_id: str) -> PregnancyProfileRead:
    profile = pregnancy_profiles_store.get(profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Pregnancy profile not found")
    return profile


@router.get("/due-soon/{days}", response_model=list[PregnancyProfileRead])
def list_due_soon_profiles(days: int = 14) -> list[PregnancyProfileRead]:
    today = date.today()
    return [
        p
        for p in pregnancy_profiles_store.values()
        if 0 <= (p.expected_due_date - today).days <= days
    ]
