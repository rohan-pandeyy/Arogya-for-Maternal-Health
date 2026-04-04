from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.db_models import TelegramConversationMapping, TelegramUserMapping, User


class TelegramRepository:
    def __init__(self, db: Session) -> None:
        self._db = db

    def get_user_mapping(self, telegram_user_id: str) -> TelegramUserMapping | None:
        return self._db.execute(
            select(TelegramUserMapping).where(TelegramUserMapping.telegram_user_id == telegram_user_id)
        ).scalar_one_or_none()

    def add_user_mapping(self, mapping: TelegramUserMapping) -> None:
        self._db.add(mapping)
        self._db.flush()

    def get_chat_mapping(self, telegram_chat_id: str) -> TelegramConversationMapping | None:
        return self._db.execute(
            select(TelegramConversationMapping).where(
                TelegramConversationMapping.telegram_chat_id == telegram_chat_id
            )
        ).scalar_one_or_none()

    def add_chat_mapping(self, mapping: TelegramConversationMapping) -> None:
        self._db.add(mapping)
        self._db.flush()

    def get_user_by_email(self, email: str) -> User | None:
        return self._db.execute(select(User).where(User.email == email)).scalar_one_or_none()

    def get_user(self, user_id: UUID) -> User | None:
        return self._db.get(User, user_id)

    def add_user(self, user: User) -> None:
        self._db.add(user)
        self._db.flush()

    def commit(self) -> None:
        self._db.commit()
