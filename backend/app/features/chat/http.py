from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.jwt import verify_jwt
from app.db.deps import get_db
from app.features.chat.service import process_chat_use_case
from app.models.schemas import ChatProcessRequest, ChatProcessResponse

router = APIRouter()


@router.post("/process", response_model=ChatProcessResponse)
def process_chat(
    payload: ChatProcessRequest,
    token_payload: dict = Depends(verify_jwt),
    db: Session = Depends(get_db),
) -> ChatProcessResponse:
    user_id = token_payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=401, detail="Missing user id in token")

    response = process_chat_use_case(
        db,
        user_id=str(user_id),
        role=token_payload.get("role"),
        message=payload.message,
        conversation_id=payload.conversation_id,
        title=payload.title,
    )

    return ChatProcessResponse(**response)
