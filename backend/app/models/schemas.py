from datetime import date, datetime, timezone
from typing import Literal
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field


class Vitals(BaseModel):
    systolic_bp: int | None = Field(default=None, ge=60, le=250)
    diastolic_bp: int | None = Field(default=None, ge=40, le=150)
    weight_kg: float | None = Field(default=None, ge=30, le=250)
    heart_rate: int | None = Field(default=None, ge=30, le=220)


class PregnancyProfileCreate(BaseModel):
    patient_id: str
    full_name: str
    age: int = Field(ge=12, le=60)
    gestational_age_weeks: int = Field(ge=1, le=45)
    expected_due_date: date
    high_risk_flag: bool = False


class PregnancyProfileRead(PregnancyProfileCreate):
    id: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class CheckupCreate(BaseModel):
    profile_id: str
    symptoms: list[str] = Field(default_factory=list)
    vitals: Vitals | None = None
    fetal_movements: int | None = Field(default=None, ge=0, le=500)
    notes: str | None = None


class CheckupRead(CheckupCreate):
    id: str
    recorded_at: datetime
    model_config = ConfigDict(from_attributes=True)


class DataIngestionRequest(BaseModel):
    profile_id: str
    source: str = Field(default="mobile_app", examples=["mobile_app", "sensor", "web"])
    captured_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    symptoms: list[str] = Field(default_factory=list)
    vitals: Vitals | None = None
    fetal_movements: int | None = Field(default=None, ge=0, le=500)

    entry_id: str = Field(default_factory=lambda: str(uuid4()))

    def to_checkup_read(self) -> CheckupRead:
        return CheckupRead(
            id=self.entry_id,
            profile_id=self.profile_id,
            symptoms=self.symptoms,
            vitals=self.vitals,
            fetal_movements=self.fetal_movements,
            notes="Auto-created from ingestion endpoint",
            recorded_at=self.captured_at,
        )


class RiskAssessment(BaseModel):
    profile_id: str
    risk_score: int = Field(ge=0, le=100)
    risk_level: str
    reasons: list[str] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=list)


class ChatProcessRequest(BaseModel):
    message: str
    conversation_id: UUID | None = None
    title: str | None = None


class ChatInput(BaseModel):
    user_id: str
    message: str
    source: Literal["telegram", "web"]


class ChatOutput(BaseModel):
    response_text: str
    metadata: dict = Field(default_factory=dict)


class ChatProcessResponse(BaseModel):
    conversation_id: str
    message_id: str
    ai_message_id: str
    response: str
    summary: str
    key_entities: list[str] = Field(default_factory=list)
    retrieved_chunks: int
    requires_google_auth: bool = False
    auth_url: str | None = None
