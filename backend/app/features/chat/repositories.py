from __future__ import annotations

from uuid import UUID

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


class ChatRepository:
    def __init__(self, db: Session) -> None:
        self._db = db

    def get_user_by_email(self, email: str) -> User | None:
        return self._db.execute(select(User).where(User.email == email)).scalar_one_or_none()

    def get_user_by_id(self, user_id: UUID) -> User | None:
        return self._db.get(User, user_id)

    def add_user(self, user: User) -> None:
        self._db.add(user)
        self._db.flush()

    def get_conversation(self, conversation_id: UUID) -> Conversation | None:
        return self._db.get(Conversation, conversation_id)

    def get_conversation_for_user(self, conversation_id: UUID, user_id: UUID) -> Conversation | None:
        return self._db.execute(
            select(Conversation).where(Conversation.id == conversation_id, Conversation.user_id == user_id)
        ).scalar_one_or_none()

    def add_conversation(self, conversation: Conversation) -> None:
        self._db.add(conversation)
        self._db.flush()

    def add_message(self, message: Message, *, flush: bool = False) -> None:
        self._db.add(message)
        if flush:
            self._db.flush()

    def list_recent_messages(self, conversation_id: UUID, limit: int) -> list[Message]:
        rows = self._db.execute(
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at.desc())
            .limit(limit)
        ).scalars()
        messages = list(rows)
        messages.reverse()
        return messages

    def list_document_chunks(self, limit: int) -> list[DocumentChunk]:
        return list(self._db.execute(select(DocumentChunk).limit(limit)).scalars().all())

    def get_conversation_memory(self, conversation_id: UUID) -> ConversationMemory | None:
        return self._db.execute(
            select(ConversationMemory).where(ConversationMemory.conversation_id == conversation_id)
        ).scalar_one_or_none()

    def update_memory(self, memory: ConversationMemory, *, summary: str, key_entities: list[str]) -> None:
        memory.summary = summary
        memory.key_entities = key_entities

    def add_memory(self, memory: ConversationMemory) -> None:
        self._db.add(memory)
        self._db.flush()

    def add_action(self, action: AgentAction) -> None:
        self._db.add(action)

    def commit(self) -> None:
        self._db.commit()
