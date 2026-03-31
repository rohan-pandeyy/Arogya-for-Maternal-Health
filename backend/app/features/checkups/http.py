from fastapi import APIRouter, HTTPException, Query

from app.features.checkups.service import CheckupsService
from app.features.shared.in_memory_repositories import checkup_repository, profile_repository
from app.models.schemas import CheckupCreate, CheckupRead

router = APIRouter()
service = CheckupsService(checkup_repository=checkup_repository, profile_repository=profile_repository)


@router.post("", response_model=CheckupRead, status_code=201)
def create_checkup(payload: CheckupCreate) -> CheckupRead:
    checkup = service.create_checkup(payload)
    if not checkup:
        raise HTTPException(status_code=404, detail="Profile not found")
    return checkup


@router.get("", response_model=list[CheckupRead])
def list_checkups(profile_id: str | None = Query(default=None)) -> list[CheckupRead]:
    return service.list_checkups(profile_id=profile_id)
