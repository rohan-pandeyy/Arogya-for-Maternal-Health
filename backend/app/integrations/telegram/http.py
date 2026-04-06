from __future__ import annotations

import logging
from pathlib import Path
from time import perf_counter
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.deps import get_db
from app.integrations.telegram.service import (
    get_random_welcome_message,
    get_conversation_id_for_chat,
    get_or_create_telegram_user_mapping,
    is_start_command,
    parse_telegram_update,
    upsert_chat_conversation_mapping,
)
from app.integrations.telegram.telegram_client import TelegramClient
from app.models.schemas import ChatInput
from app.services.chat_pipeline import process_chat
from app.voice.stt import STTError, transcribe_audio
from app.voice.telegram_audio import TelegramAudioError, download_voice_file
from app.voice.tts.base import TTSError
from app.voice.tts.manager import tts_manager

logger = logging.getLogger(__name__)

router = APIRouter()


def _require_telegram_client() -> TelegramClient:
    if not settings.TELEGRAM_BOT_TOKEN:
        raise HTTPException(status_code=503, detail="Telegram bot token is not configured")
    return TelegramClient(settings.TELEGRAM_BOT_TOKEN, settings.TELEGRAM_API_BASE)


@router.get("/bot-link")
def telegram_bot_link() -> dict:
    client = _require_telegram_client()
    try:
        bot = client.get_me()
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Unable to resolve Telegram bot") from exc

    username = bot.get("username")
    if not isinstance(username, str) or not username:
        raise HTTPException(status_code=503, detail="Telegram bot username is unavailable")

    return {"url": f"https://t.me/{username}"}


@router.post("/webhook")
def telegram_webhook(
    payload: dict,
    request: Request,
    db: Session = Depends(get_db),
) -> dict:
    secret = settings.TELEGRAM_WEBHOOK_SECRET
    if secret:
        incoming_secret = request.headers.get("X-Telegram-Bot-Api-Secret-Token")
        if incoming_secret != secret:
            raise HTTPException(status_code=401, detail="Invalid Telegram webhook secret")

    parsed = parse_telegram_update(payload)
    if not parsed:
        logger.warning("Unsupported Telegram update shape", extra={"update": payload})
        return {"ok": True, "ignored": "unsupported_update"}

    client = _require_telegram_client()

    if parsed.voice_file_id:
        voice_start = perf_counter()
        local_voice_path: str | None = None
        tts_path: str | None = None

        try:
            user_mapping = get_or_create_telegram_user_mapping(db, parsed.telegram_user_id)

            local_voice_path = download_voice_file(parsed.voice_file_id)
            transcription = transcribe_audio(local_voice_path)
            logger.info(
                "Transcribed Telegram voice message",
                extra={
                    "telegram_message_id": parsed.message_id,
                    "telegram_user_id": parsed.telegram_user_id,
                    "transcription": transcription,
                },
            )

            conversation_id = get_conversation_id_for_chat(db, parsed.chat_id)
            output = process_chat(
                db,
                ChatInput(
                    user_id=str(user_mapping.user_id),
                    message=transcription,
                    source="telegram",
                ),
                conversation_id=conversation_id,
                title="Telegram chat",
            )

            conversation_id_str = output.metadata.get("conversation_id")
            if conversation_id_str:
                upsert_chat_conversation_mapping(
                    db,
                    telegram_chat_id=parsed.chat_id,
                    telegram_user_mapping_id=user_mapping.id,
                    conversation_id=UUID(conversation_id_str),
                )

            try:
                tts_path = tts_manager.generate(output.response_text)
                client.send_voice_message(parsed.chat_id, tts_path)
            except TTSError:
                logger.exception(
                    "Telegram TTS failed; sending text fallback",
                    extra={"telegram_message_id": parsed.message_id},
                )
                client.send_text_message(parsed.chat_id, output.response_text)

            processing_ms = round((perf_counter() - voice_start) * 1000, 2)
            logger.info(
                "Processed Telegram voice message",
                extra={
                    "telegram_update_id": parsed.update_id,
                    "telegram_message_id": parsed.message_id,
                    "telegram_user_id": parsed.telegram_user_id,
                    "processing_time_ms": processing_ms,
                },
            )
            return {"ok": True, "handled": "voice"}
        except (TelegramAudioError, STTError):
            logger.exception(
                "Telegram voice processing failed before chat; sending text fallback",
                extra={"telegram_update_id": parsed.update_id, "telegram_message_id": parsed.message_id},
            )
            client.send_text_message(parsed.chat_id, settings.TELEGRAM_FALLBACK_MESSAGE)
            return {"ok": True, "error": "voice_processing_failed"}
        except Exception:
            logger.exception(
                "Telegram voice processing failed",
                extra={"telegram_update_id": parsed.update_id, "telegram_message_id": parsed.message_id},
            )
            client.send_text_message(parsed.chat_id, settings.TELEGRAM_FALLBACK_MESSAGE)
            return {"ok": True, "error": "voice_processing_failed"}
        finally:
            if local_voice_path:
                Path(local_voice_path).unlink(missing_ok=True)
            if tts_path:
                Path(tts_path).unlink(missing_ok=True)

    if not parsed.message_text:
        client.send_text_message(parsed.chat_id, settings.TELEGRAM_FALLBACK_MESSAGE)
        logger.info(
            "Ignored empty Telegram message",
            extra={"telegram_message_id": parsed.message_id, "telegram_chat_id": parsed.chat_id},
        )
        return {"ok": True, "ignored": "empty_message"}

    try:
        user_mapping = get_or_create_telegram_user_mapping(db, parsed.telegram_user_id)

        if is_start_command(parsed.message_text):
            welcome_message = get_random_welcome_message()
            client.send_text_message(parsed.chat_id, welcome_message)
            logger.info(
                "Processed Telegram start command",
                extra={
                    "telegram_update_id": parsed.update_id,
                    "telegram_message_id": parsed.message_id,
                    "telegram_user_id": parsed.telegram_user_id,
                    "internal_user_id": str(user_mapping.user_id),
                },
            )
            return {"ok": True, "handled": "start_command"}

        conversation_id = get_conversation_id_for_chat(db, parsed.chat_id)

        start = perf_counter()
        output = process_chat(
            db,
            ChatInput(
                user_id=str(user_mapping.user_id),
                message=parsed.message_text,
                source="telegram",
            ),
            conversation_id=conversation_id,
            title="Telegram chat",
        )
        latency_ms = round((perf_counter() - start) * 1000, 2)

        conversation_id_str = output.metadata.get("conversation_id")
        if conversation_id_str:
            upsert_chat_conversation_mapping(
                db,
                telegram_chat_id=parsed.chat_id,
                telegram_user_mapping_id=user_mapping.id,
                conversation_id=UUID(conversation_id_str),
            )

        client.send_text_message(parsed.chat_id, output.response_text)

        logger.info(
            "Processed Telegram message",
            extra={
                "telegram_update_id": parsed.update_id,
                "telegram_message_id": parsed.message_id,
                "telegram_user_id": parsed.telegram_user_id,
                "internal_user_id": str(user_mapping.user_id),
                "conversation_id": conversation_id_str,
                "pipeline_latency_ms": latency_ms,
            },
        )
        return {"ok": True}
    except Exception:
        logger.exception(
            "Telegram processing failed",
            extra={"telegram_update_id": parsed.update_id, "telegram_message_id": parsed.message_id},
        )
        client.send_text_message(parsed.chat_id, settings.TELEGRAM_FALLBACK_MESSAGE)
        return {"ok": True, "error": "processing_failed"}
