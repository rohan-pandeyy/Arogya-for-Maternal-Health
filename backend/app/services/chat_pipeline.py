from __future__ import annotations

from datetime import datetime
import logging
from time import perf_counter
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy.orm import Session

from app.features.chat.repositories import ChatRepository
from app.actions import ActionExtractionError, execute_action, extract_action, format_action_result
from app.core.config import settings
from app.intent.classifier import classify_intent
from app.llm.ollama_client import OllamaClientError, generate_response as generate_ollama_response
from app.llm.prompt_builder import build_prompt
from app.memory.profile_extractor import extract_profile_updates
from app.memory.profile_loader import get_user_profile
from app.memory.profile_manager import update_user_profile
from app.rag.retrieval import retrieve_chunks
from app.services.google_oauth_service import GoogleOAuthServiceError, build_google_auth_url_for_user
from app.services.google_token_service import get_google_credentials_for_user
from app.utils.datetime_parser import DateTimeParseError, parse_natural_datetime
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
FALLBACK_RESPONSE = (
    "I am having trouble generating a detailed response right now. "
    "Please try again in a moment. If this is urgent, contact your doctor immediately."
)

logger = logging.getLogger(__name__)


def _looks_like_reminder_request(message: str) -> bool:
    lowered = message.lower()
    reminder_terms = ("remind", "reminder", "calendar", "schedule")
    return any(term in lowered for term in reminder_terms)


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
    intent: str,
) -> AgentAction:
    return AgentAction(
        id=uuid4(),
        conversation_id=conversation_id,
        action_type="chat_process",
        input={
            "message": message,
            "conversation_id": str(conversation_id),
            "retrieved_chunks": retrieved_chunks_count,
            "intent": intent,
        },
        output={
            "response": response_text,
            "summary": summary,
            "key_entities": key_entities,
        },
    )


def generate_fallback_response(message: str, key_entities: list[str]) -> str:
    if "pain" in message.lower() or "bleeding" in message.lower():
        return (
            "I am sorry you are feeling unwell. Because you mentioned a potentially urgent "
            "symptom, please seek medical care or contact your doctor as soon as possible."
        )

    return FALLBACK_RESPONSE


def generate_ai_response(
    *,
    message: str,
    summary: str,
    retrieved_chunks: list[str],
    recent_messages: list[Message],
    user_profile: dict,
    intent: str,
    key_entities: list[str],
) -> str:
    if settings.LLM_PROVIDER.lower() != "ollama":
        logger.warning("Unsupported LLM provider configured", extra={"provider": settings.LLM_PROVIDER})
        return generate_fallback_response(message, key_entities)

    prompt = build_prompt(
        user_message=message,
        memory=summary,
        retrieved_chunks=retrieved_chunks,
        recent_messages=recent_messages,
        user_profile=user_profile,
        intent=intent,
    )

    started_at = perf_counter()
    try:
        response_text = generate_ollama_response(prompt)
        latency_ms = round((perf_counter() - started_at) * 1000, 2)
        logger.info(
            "Generated chat response via Ollama",
            extra={
                "provider": settings.LLM_PROVIDER,
                "model": settings.OLLAMA_MODEL,
                "prompt_length": len(prompt),
                "response_time_ms": latency_ms,
            },
        )
        return response_text or FALLBACK_RESPONSE
    except OllamaClientError as exc:
        latency_ms = round((perf_counter() - started_at) * 1000, 2)
        logger.warning(
            "Ollama generation failed; using fallback response",
            extra={
                "provider": settings.LLM_PROVIDER,
                "model": settings.OLLAMA_MODEL,
                "error": str(exc),
                "prompt_length": len(prompt),
                "response_time_ms": latency_ms,
            },
        )
        return generate_fallback_response(message, key_entities)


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
    intent = classify_intent(chat_input.message)
    intent_confidence: float | None = None
    logger.info(
        "Intent classified",
        extra={
            "intent": intent,
            "message": chat_input.message,
            "confidence": intent_confidence,
        },
    )

    if intent in {"info_query", "symptom_check"}:
        retrieved_chunks = retrieve_chunks(chat_input.message, top_k=MAX_RETRIEVED_CHUNKS, db=db)
    else:
        retrieved_chunks = []
    retrieved_chunks_count = len(retrieved_chunks)
    user_profile = get_user_profile(str(user.id), db=db)

    summary = build_summary(recent_messages)
    key_entities = extract_key_entities(chat_input.message)
    memory = upsert_memory(db, conversation.id, summary, key_entities)
    action_response_metadata: dict[str, Any] = {}

    if intent == "action_request":
        try:
            extracted = extract_action(chat_input.message)
            action_name = str(extracted.get("action", "unknown"))
            action_params = extracted.get("parameters", {})

            if action_name == "create_reminder":
                raw_datetime = action_params.get("datetime")
                if not isinstance(raw_datetime, str) or not raw_datetime.strip():
                    response_text = (
                        "I couldn't understand the time. Try something like 'tomorrow at 5pm'."
                    )
                    action_response_metadata = {"error": "invalid_datetime"}
                    action_name = "unknown"
                else:
                    try:
                        action_params["datetime"] = parse_natural_datetime(raw_datetime)
                    except DateTimeParseError:
                        response_text = (
                            "I couldn't understand the time. Try something like 'tomorrow at 5pm'."
                        )
                        action_response_metadata = {"error": "invalid_datetime"}
                        action_name = "unknown"

            if action_name == "unknown" and action_response_metadata.get("error") == "invalid_datetime":
                pass
            else:
                google_credentials = get_google_credentials_for_user(db, str(user.id))
                google_auth_url: str | None = None
                if not google_credentials:
                    try:
                        google_auth_url = build_google_auth_url_for_user(str(user.id))
                    except GoogleOAuthServiceError:
                        logger.info(
                            "Google auth URL unavailable for user",
                            extra={
                                "user_id": str(user.id),
                                "conversation_id": str(conversation.id),
                            },
                        )

                action_context: dict[str, Any] = {
                    "user_id": str(user.id),
                    "source": chat_input.source,
                    "google_credentials": google_credentials,
                    "google_auth_url": google_auth_url,
                }
                logger.info(
                    "Action extracted",
                    extra={
                        "action": action_name,
                        "parameters": action_params,
                        "user_id": str(user.id),
                        "conversation_id": str(conversation.id),
                    },
                )

                action_result = execute_action(action_name, action_params, action_context)
                logger.info(
                    "Action result",
                    extra={
                        "action": action_name,
                        "parameters": action_params,
                        "result": action_result,
                        "user_id": str(user.id),
                        "conversation_id": str(conversation.id),
                    },
                )

                if action_result.get("requires_google_auth"):
                    action_response_metadata = {
                        "requires_google_auth": True,
                        "auth_url": action_result.get("auth_url"),
                    }

                response_text = format_action_result(action_result)
        except ActionExtractionError:
            # If extraction fails, continue with normal conversational generation.
            logger.warning(
                "Action extraction failed; falling back to standard response generation",
                extra={
                    "user_message": chat_input.message,
                    "user_id": str(user.id),
                    "conversation_id": str(conversation.id),
                },
                exc_info=True,
            )
            if _looks_like_reminder_request(chat_input.message):
                response_text = (
                    "I can help with that reminder, but I wasn't fully sure about the time. "
                    "Please try phrasing it like 'today at 8am', 'today at 8pm', or 'in 2 hours'."
                )
            else:
                response_text = generate_ai_response(
                    message=chat_input.message,
                    summary=summary,
                    retrieved_chunks=retrieved_chunks,
                    recent_messages=recent_messages,
                    user_profile=user_profile,
                    intent=intent,
                    key_entities=key_entities,
                )
    else:
        response_text = generate_ai_response(
            message=chat_input.message,
            summary=summary,
            retrieved_chunks=retrieved_chunks,
            recent_messages=recent_messages,
            user_profile=user_profile,
            intent=intent,
            key_entities=key_entities,
        )

    try:
        profile_updates = extract_profile_updates(chat_input.message)
        if profile_updates:
            update_user_profile(str(user.id), profile_updates, db=db)
    except Exception:
        # Profile extraction/update must never block chat flow.
        logger.debug("Profile update skipped due to extraction error", exc_info=True)

    ai_message = _build_ai_message(conversation.id, response_text, retrieved_chunks_count)
    action = _build_action_log(
        conversation_id=conversation.id,
        message=chat_input.message,
        response_text=response_text,
        summary=summary,
        key_entities=key_entities,
        retrieved_chunks_count=retrieved_chunks_count,
        intent=intent,
    )
    repository.add_message(ai_message)
    ai_message.metadata_ = {"retrieved_chunks": retrieved_chunks_count, "intent": intent}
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
            "intent": intent,
            **action_response_metadata,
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
