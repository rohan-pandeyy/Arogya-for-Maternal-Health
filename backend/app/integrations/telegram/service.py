from __future__ import annotations

from dataclasses import dataclass
import random
from uuid import UUID, uuid4

from sqlalchemy.orm import Session

from app.integrations.telegram.repositories import TelegramRepository
from app.models.db_models import TelegramConversationMapping, TelegramUserMapping, User
from app.models.enums import UserRole

START_COMMAND = "/start"

WELCOME_MESSAGES = [
    "Welcome to Arogya for Maternal Health. I am here to support you through your maternal health journey.",
    "Hi and welcome. I can help with maternal health questions, symptoms, and safe next steps.",
    "Welcome aboard, I'm your personal maternal health assistant. Share how you are feeling, and I will guide you with practical advice.",
    "Hello. I am your maternal health assistant and ready whenever you want to chat.",
]


@dataclass
class ParsedTelegramUpdate:
    update_id: int | None
    message_id: int | None
    telegram_user_id: str
    chat_id: str
    message_text: str | None
    voice_file_id: str | None


def is_start_command(message_text: str) -> bool:
    normalized = message_text.strip().lower()
    return normalized == START_COMMAND or normalized.startswith(f"{START_COMMAND} ")


def get_random_welcome_message() -> str:
    return random.choice(WELCOME_MESSAGES)


def parse_telegram_update(update: dict) -> ParsedTelegramUpdate | None:
    message = update.get("message") or update.get("edited_message")
    if not isinstance(message, dict):
        return None

    from_user = message.get("from") or {}
    chat = message.get("chat") or {}

    telegram_user_id_raw = from_user.get("id")
    chat_id_raw = chat.get("id")
    if telegram_user_id_raw is None or chat_id_raw is None:
        return None

    text = message.get("text")
    normalized_text = text.strip() if isinstance(text, str) else None
    voice = message.get("voice")
    voice_file_id = voice.get("file_id") if isinstance(voice, dict) else None

    return ParsedTelegramUpdate(
        update_id=update.get("update_id"),
        message_id=message.get("message_id"),
        telegram_user_id=str(telegram_user_id_raw),
        chat_id=str(chat_id_raw),
        message_text=normalized_text,
        voice_file_id=str(voice_file_id) if isinstance(voice_file_id, str) else None,
    )


def get_or_create_telegram_user_mapping(db: Session, telegram_user_id: str) -> TelegramUserMapping:
    repository = TelegramRepository(db)
    existing_mapping = repository.get_user_mapping(telegram_user_id)
    if existing_mapping:
        return existing_mapping

    generated_email = f"telegram_{telegram_user_id}@telegram.local"
    user = repository.get_user_by_email(generated_email)
    if not user:
        user = User(
            id=uuid4(),
            email=generated_email,
            password_hash="external_auth",
            role=UserRole.PATIENT,
            is_active=True,
        )
        repository.add_user(user)

    mapping = TelegramUserMapping(
        id=uuid4(),
        telegram_user_id=telegram_user_id,
        user_id=user.id,
    )
    repository.add_user_mapping(mapping)
    repository.commit()
    return mapping


def get_conversation_id_for_chat(db: Session, telegram_chat_id: str) -> UUID | None:
    repository = TelegramRepository(db)
    mapping = repository.get_chat_mapping(telegram_chat_id)
    return mapping.conversation_id if mapping else None


def upsert_chat_conversation_mapping(
    db: Session,
    *,
    telegram_chat_id: str,
    telegram_user_mapping_id: UUID,
    conversation_id: UUID,
) -> None:
    repository = TelegramRepository(db)
    mapping = repository.get_chat_mapping(telegram_chat_id)

    if mapping:
        mapping.conversation_id = conversation_id
        mapping.telegram_user_mapping_id = telegram_user_mapping_id
        repository.commit()
        return

    repository.add_chat_mapping(
        TelegramConversationMapping(
            id=uuid4(),
            telegram_chat_id=telegram_chat_id,
            telegram_user_mapping_id=telegram_user_mapping_id,
            conversation_id=conversation_id,
        )
    )
    repository.commit()
