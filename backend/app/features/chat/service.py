from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy.orm import Session

from app.models.schemas import ChatInput
from app.services.chat_pipeline import process_chat


def process_chat_use_case(
    db: Session,
    *,
    email: str,
    role: str | None,
    message: str,
    conversation_id: UUID | None = None,
    title: str | None = None,
) -> dict[str, Any]:
    output = process_chat(
        db,
        ChatInput(user_id=email, message=message, source="web"),
        role=role,
        conversation_id=conversation_id,
        title=title,
    )
    metadata = output.metadata
    return {
        "conversation_id": metadata.get("conversation_id", ""),
        "message_id": metadata.get("message_id", ""),
        "ai_message_id": metadata.get("ai_message_id", ""),
        "response": output.response_text,
        "summary": metadata.get("summary", ""),
        "key_entities": metadata.get("key_entities", []),
        "retrieved_chunks": metadata.get("retrieved_chunks", 0),
    }
