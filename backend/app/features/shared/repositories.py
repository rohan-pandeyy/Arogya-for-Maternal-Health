from __future__ import annotations

from datetime import date
from typing import Protocol

from app.models.schemas import CheckupRead, PregnancyProfileRead


class PregnancyProfileRepository(Protocol):
    def create(self, profile: PregnancyProfileRead) -> None: ...

    def list_all(self) -> list[PregnancyProfileRead]: ...

    def get(self, profile_id: str) -> PregnancyProfileRead | None: ...

    def exists(self, profile_id: str) -> bool: ...

    def list_due_soon(self, today: date, days: int) -> list[PregnancyProfileRead]: ...


class CheckupRepository(Protocol):
    def create(self, checkup: CheckupRead) -> None: ...

    def list_all(self) -> list[CheckupRead]: ...

    def list_for_profile(self, profile_id: str) -> list[CheckupRead]: ...


class IngestionEventRepository(Protocol):
    def append(self, event: dict) -> None: ...
