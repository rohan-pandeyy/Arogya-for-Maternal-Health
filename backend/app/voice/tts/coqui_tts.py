"""Local Coqui / pyttsx3 TTS provider (offline fallback)."""

from __future__ import annotations

import logging
import tempfile
from pathlib import Path
from uuid import uuid4

from app.core.config import settings
from app.voice.tts.base import TTSError, TTSProvider

logger = logging.getLogger(__name__)


class CoquiTTS(TTSProvider):
    """Offline TTS using *pyttsx3* (SAPI5 / espeak / nsss).

    This provider works without network access and serves as the default
    fallback.  It honours the existing ``TTS_VOICE_NAME`` and ``TTS_RATE``
    settings from :pydata:`app.core.config.settings`.

    .. note::
        The output format is WAV (pyttsx3 limitation).  Telegram accepts
        WAV files through its ``sendVoice`` endpoint, but for best
        compatibility upstream code may want to transcode to OGG/Opus.
    """

    def generate(self, text: str) -> str:
        """Synthesise *text* locally and write a WAV file to temp storage."""
        import pyttsx3  # lazy import – keeps startup fast when unused

        normalized = text.strip()
        if not normalized:
            raise TTSError("Cannot generate speech for empty text")

        output_path = Path(tempfile.gettempdir()) / f"tts_coqui_{uuid4()}.wav"

        try:
            engine = pyttsx3.init()

            if settings.TTS_RATE > 0:
                engine.setProperty("rate", settings.TTS_RATE)

            if settings.TTS_VOICE_NAME:
                requested = settings.TTS_VOICE_NAME.lower()
                for voice in engine.getProperty("voices"):
                    name = getattr(voice, "name", "")
                    voice_id = getattr(voice, "id", "")
                    if requested in f"{name} {voice_id}".lower():
                        engine.setProperty("voice", voice_id)
                        break

            engine.save_to_file(normalized, str(output_path))
            engine.runAndWait()
            engine.stop()

            if not output_path.exists() or output_path.stat().st_size == 0:
                raise TTSError("Generated speech file is empty")
        except TTSError:
            raise
        except Exception as exc:
            raise TTSError("Coqui/pyttsx3 synthesis failed") from exc

        logger.info("Coqui TTS generated %s", output_path)
        return str(output_path)
