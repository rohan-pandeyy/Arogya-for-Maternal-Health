from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.db_models import (
    AgentAction,
    Conversation,
    ConversationMemory,
    DocumentChunk,
    Message,
    User,
)
from app.models.enums import MessageSender, UserRole

MAX_RECENT_MESSAGES = 8
MAX_RETRIEVED_CHUNKS = 5


def get_or_create_user(db: Session, email: str, role: str | None) -> User:
    existing = db.execute(select(User).where(User.email == email)).scalar_one_or_none()
    if existing:
        return existing

    normalized_role = (role or "patient").lower()
    try:
        user_role = UserRole(normalized_role)
    except ValueError:
        user_role = UserRole.PATIENT

    user = User(
        id=uuid4(),
        email=email,
        password_hash="external_auth",
        role=user_role,
        is_active=True,
    )
    db.add(user)
    db.flush()
    return user


def load_conversation(
    db: Session,
    user_id: UUID,
    conversation_id: UUID | None,
    title: str | None,
) -> Conversation:
    if conversation_id:
        conversation = db.get(Conversation, conversation_id)
        if conversation:
            return conversation

    conversation = Conversation(
        id=uuid4(),
        user_id=user_id,
        title=title,
    )
    db.add(conversation)
    db.flush()
    return conversation


def fetch_recent_messages(db: Session, conversation_id: UUID) -> list[Message]:
    rows = db.execute(
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.desc())
        .limit(MAX_RECENT_MESSAGES)
    ).scalars()
    messages = list(rows)
    messages.reverse()
    return messages


def fetch_relevant_chunks(db: Session) -> list[DocumentChunk]:
    return list(
        db.execute(select(DocumentChunk).limit(MAX_RETRIEVED_CHUNKS)).scalars().all()
    )


def extract_key_entities(message: str) -> list[str]:
    tokens = [token.strip(".,!?;:").lower() for token in message.split()]
    keywords = [token for token in tokens if len(token) > 3]
    return sorted(set(keywords))[:10]


def build_summary(messages: list[Message]) -> str:
    if not messages:
        return ""

    parts: list[str] = []
    for msg in messages:
        sender = msg.sender.value
        content = msg.content.strip().replace("\n", " ")
        parts.append(f"{sender}: {content}")

    summary = " | ".join(parts)
    return summary[:800]


def upsert_memory(
    db: Session,
    conversation_id: UUID,
    summary: str,
    key_entities: list[str],
) -> ConversationMemory:
    memory = db.execute(
        select(ConversationMemory).where(ConversationMemory.conversation_id == conversation_id)
    ).scalar_one_or_none()

    payload = {
        "summary": summary,
        "key_entities": key_entities,
        "updated_at": datetime.utcnow(),
    }

    if memory:
        for key, value in payload.items():
            setattr(memory, key, value)
        db.flush()
        return memory

    memory = ConversationMemory(
        id=uuid4(),
        conversation_id=conversation_id,
        summary=summary,
        key_entities=key_entities,
        updated_at=datetime.utcnow(),
    )
    db.add(memory)
    db.flush()
    return memory


def generate_response(message: str, summary: str, key_entities: list[str]) -> str:
    if "pain" in message.lower() or "bleeding" in message.lower():
        return (
            "I am sorry you are feeling unwell. Because you mentioned a potentially urgent "
            "symptom, please seek medical care or contact your doctor as soon as possible."
        )

    entities = ", ".join(key_entities[:3])
    if entities:
        return (
            "Thanks for sharing. I noted the following details: "
            f"{entities}. I will use this context to guide future advice."
        )

    return "Thanks for sharing. I have recorded this update and will use it for next steps."


def process_chat_message(
    db: Session,
    *,
    email: str,
    role: str | None,
    message: str,
    conversation_id: UUID | None = None,
    title: str | None = None,
) -> dict[str, Any]:
    user = get_or_create_user(db, email=email, role=role)
    conversation = load_conversation(db, user_id=user.id, conversation_id=conversation_id, title=title)

    user_message = Message(
        id=uuid4(),
        conversation_id=conversation.id,
        sender=MessageSender.USER,
        content=message,
    )
    db.add(user_message)
    db.flush()

    recent_messages = fetch_recent_messages(db, conversation.id)
    retrieved_chunks = fetch_relevant_chunks(db)

    summary = build_summary(recent_messages)
    key_entities = extract_key_entities(message)
    memory = upsert_memory(db, conversation.id, summary, key_entities)

    response_text = generate_response(message, summary, key_entities)

    ai_message = Message(
        id=uuid4(),
        conversation_id=conversation.id,
        sender=MessageSender.AI,
        content=response_text,
        metadata_={"retrieved_chunks": len(retrieved_chunks)},
    )
    db.add(ai_message)

    action = AgentAction(
        id=uuid4(),
        conversation_id=conversation.id,
        action_type="chat_process",
        input={
            "message": message,
            "conversation_id": str(conversation.id),
            "retrieved_chunks": len(retrieved_chunks),
        },
        output={
            "response": response_text,
            "summary": summary,
            "key_entities": key_entities,
        },
    )
    db.add(action)

    db.commit()

    return {
        "conversation_id": str(conversation.id),
        "message_id": str(user_message.id),
        "ai_message_id": str(ai_message.id),
        "response": response_text,
        "summary": memory.summary,
        "key_entities": memory.key_entities or [],
        "retrieved_chunks": len(retrieved_chunks),
    }
