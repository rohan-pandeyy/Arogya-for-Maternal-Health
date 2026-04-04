from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy.orm import Session

from app.features.chat.repositories import ChatRepository
from app.models.db_models import (
    AgentAction,
    Conversation,
    ConversationMemory,
    Message,
    User,
)
from app.models.enums import MessageSender, UserRole
from app.models.schemas import ChatInput, ChatOutput

MAX_RECENT_MESSAGES = 8
MAX_RETRIEVED_CHUNKS = 5


def get_or_create_user(db: Session, email: str, role: str | None) -> User:
    repository = ChatRepository(db)
    existing = repository.get_user_by_email(email)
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
    repository.add_user(user)
    return user


def resolve_user(db: Session, *, user_id: str, source: str, role: str | None) -> User:
    repository = ChatRepository(db)

    try:
        internal_user_id = UUID(user_id)
        existing = repository.get_user_by_id(internal_user_id)
        if existing:
            return existing
    except ValueError:
        pass

    email = user_id if "@" in user_id else f"{source}_{user_id}@external.local"
    return get_or_create_user(db, email=email, role=role)


def load_conversation(
    db: Session,
    user_id: UUID,
    conversation_id: UUID | None,
    title: str | None,
) -> Conversation:
    repository = ChatRepository(db)

    if conversation_id:
        conversation = repository.get_conversation_for_user(conversation_id, user_id)
        if conversation:
            return conversation

    conversation = Conversation(
        id=uuid4(),
        user_id=user_id,
        title=title,
    )
    repository.add_conversation(conversation)
    return conversation


def fetch_recent_messages(db: Session, conversation_id: UUID) -> list[Message]:
    repository = ChatRepository(db)
    return repository.list_recent_messages(conversation_id, MAX_RECENT_MESSAGES)


def fetch_relevant_chunks(db: Session) -> int:
    repository = ChatRepository(db)
    return len(repository.list_document_chunks(MAX_RETRIEVED_CHUNKS))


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
    repository = ChatRepository(db)
    memory = repository.get_conversation_memory(conversation_id)

    updated_at = datetime.utcnow()

    if memory:
        repository.update_memory(memory, summary=summary, key_entities=key_entities)
        memory.updated_at = updated_at
        return memory

    memory = ConversationMemory(
        id=uuid4(),
        conversation_id=conversation_id,
        summary=summary,
        key_entities=key_entities,
        updated_at=updated_at,
    )
    repository.add_memory(memory)
    return memory


def _build_user_message(conversation_id: UUID, message: str) -> Message:
    return Message(
        id=uuid4(),
        conversation_id=conversation_id,
        sender=MessageSender.USER,
        content=message,
    )


def _build_ai_message(conversation_id: UUID, response_text: str, retrieved_chunks_count: int) -> Message:
    return Message(
        id=uuid4(),
        conversation_id=conversation_id,
        sender=MessageSender.AI,
        content=response_text,
        metadata_={"retrieved_chunks": retrieved_chunks_count},
    )


def _build_action_log(
    conversation_id: UUID,
    message: str,
    response_text: str,
    summary: str,
    key_entities: list[str],
    retrieved_chunks_count: int,
) -> AgentAction:
    return AgentAction(
        id=uuid4(),
        conversation_id=conversation_id,
        action_type="chat_process",
        input={
            "message": message,
            "conversation_id": str(conversation_id),
            "retrieved_chunks": retrieved_chunks_count,
        },
        output={
            "response": response_text,
            "summary": summary,
            "key_entities": key_entities,
        },
    )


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


def process_chat(
    db: Session,
    chat_input: ChatInput,
    *,
    role: str | None = None,
    conversation_id: UUID | None = None,
    title: str | None = None,
) -> ChatOutput:
    repository = ChatRepository(db)

    user = resolve_user(db, user_id=chat_input.user_id, source=chat_input.source, role=role)
    conversation = load_conversation(db, user_id=user.id, conversation_id=conversation_id, title=title)

    user_message = _build_user_message(conversation.id, chat_input.message)
    repository.add_message(user_message, flush=True)

    recent_messages = fetch_recent_messages(db, conversation.id)
    retrieved_chunks_count = fetch_relevant_chunks(db)

    summary = build_summary(recent_messages)
    key_entities = extract_key_entities(chat_input.message)
    memory = upsert_memory(db, conversation.id, summary, key_entities)

    response_text = generate_response(chat_input.message, summary, key_entities)

    ai_message = _build_ai_message(conversation.id, response_text, retrieved_chunks_count)
    action = _build_action_log(
        conversation_id=conversation.id,
        message=chat_input.message,
        response_text=response_text,
        summary=summary,
        key_entities=key_entities,
        retrieved_chunks_count=retrieved_chunks_count,
    )
    repository.add_message(ai_message)
    repository.add_action(action)

    repository.commit()

    return ChatOutput(
        response_text=response_text,
        metadata={
            "source": chat_input.source,
            "conversation_id": str(conversation.id),
            "message_id": str(user_message.id),
            "ai_message_id": str(ai_message.id),
            "summary": memory.summary,
            "key_entities": memory.key_entities or [],
            "retrieved_chunks": retrieved_chunks_count,
        },
    )


def process_chat_message(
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
