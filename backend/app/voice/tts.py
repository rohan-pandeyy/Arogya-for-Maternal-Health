from __future__ import annotations

import tempfile
from pathlib import Path
from uuid import uuid4

import pyttsx3

from app.core.config import settings


class TTSError(Exception):
    """Raised when text-to-speech generation fails."""


def text_to_speech(text: str) -> str:
    normalized = text.strip()
    if not normalized:
        raise TTSError("Cannot generate speech for empty text")

    output_path = Path(tempfile.gettempdir()) / f"tts_reply_{uuid4()}.wav"

    try:
        engine = pyttsx3.init()

        if settings.TTS_RATE > 0:
            engine.setProperty("rate", settings.TTS_RATE)

        if settings.TTS_VOICE_NAME:
            requested_voice = settings.TTS_VOICE_NAME.lower()
            for voice in engine.getProperty("voices"):
                name = getattr(voice, "name", "")
                voice_id = getattr(voice, "id", "")
                if requested_voice in f"{name} {voice_id}".lower():
                    engine.setProperty("voice", voice_id)
                    break

        engine.save_to_file(normalized, str(output_path))
        engine.runAndWait()
        engine.stop()

        if not output_path.exists() or output_path.stat().st_size == 0:
            raise TTSError("Generated speech file is empty")
    except Exception as exc:  # pragma: no cover - runtime dependency specific
        raise TTSError("Failed to generate speech audio") from exc

    return str(output_path)
