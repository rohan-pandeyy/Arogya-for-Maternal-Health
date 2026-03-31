from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy.orm import Session

from app.services.chat_pipeline import process_chat_message


def process_chat_use_case(
    db: Session,
    *,
    email: str,
    role: str | None,
    message: str,
    conversation_id: UUID | None = None,
    title: str | None = None,
) -> dict[str, Any]:
    return process_chat_message(
        db,
        email=email,
        role=role,
        message=message,
        conversation_id=conversation_id,
        title=title,
    )
