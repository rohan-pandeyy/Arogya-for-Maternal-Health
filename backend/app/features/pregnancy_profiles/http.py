from fastapi import APIRouter, HTTPException

from app.features.pregnancy_profiles.service import PregnancyProfilesService
from app.features.shared.in_memory_repositories import profile_repository
from app.models.schemas import PregnancyProfileCreate, PregnancyProfileRead

router = APIRouter()
service = PregnancyProfilesService(profile_repository)


@router.post("", response_model=PregnancyProfileRead, status_code=201)
def create_profile(payload: PregnancyProfileCreate) -> PregnancyProfileRead:
    return service.create_profile(payload)


@router.get("", response_model=list[PregnancyProfileRead])
def list_profiles() -> list[PregnancyProfileRead]:
    return service.list_profiles()


@router.get("/{profile_id}", response_model=PregnancyProfileRead)
def get_profile(profile_id: str) -> PregnancyProfileRead:
    profile = service.get_profile(profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Pregnancy profile not found")
    return profile


@router.get("/due-soon/{days}", response_model=list[PregnancyProfileRead])
def list_due_soon_profiles(days: int = 14) -> list[PregnancyProfileRead]:
    return service.list_due_soon_profiles(days)
