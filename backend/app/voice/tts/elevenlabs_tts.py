"""ElevenLabs cloud TTS provider."""

from __future__ import annotations

import logging
import os
import tempfile
from pathlib import Path
from uuid import uuid4

import httpx

from app.voice.tts.base import TTSError, TTSProvider

logger = logging.getLogger(__name__)

_ELEVENLABS_API_BASE = "https://api.elevenlabs.io/v1"


class ElevenLabsTTS(TTSProvider):
    """Generates speech using the ElevenLabs REST API.

    Required environment variables
    ------------------------------
    ELEVENLABS_API_KEY : str
        Secret API key for ElevenLabs.
    ELEVENLABS_VOICE_ID : str
        Target voice identifier (defaults to ``"21m00Tcm4TlvDq8ikWAM"`` –
        the *Rachel* preset voice).
    """

    def __init__(self) -> None:
        self.api_key: str = os.getenv("ELEVENLABS_API_KEY", "")
        self.voice_id: str = os.getenv("ELEVENLABS_VOICE_ID", "21m00Tcm4TlvDq8ikWAM")
        self.model_id: str = os.getenv("ELEVENLABS_MODEL_ID", "eleven_monolingual_v1")

        if not self.api_key:
            raise TTSError(
                "ELEVENLABS_API_KEY is not set – "
                "cannot initialise ElevenLabs TTS provider"
            )

    # ------------------------------------------------------------------

    def generate(self, text: str) -> str:
        """Call ElevenLabs and save the returned audio as an OGG file."""
        normalized = text.strip()
        if not normalized:
            raise TTSError("Cannot generate speech for empty text")

        url = f"{_ELEVENLABS_API_BASE}/text-to-speech/{self.voice_id}"
        headers = {
            "xi-api-key": self.api_key,
            "Content-Type": "application/json",
            "Accept": "audio/mpeg",
        }
        payload = {
            "text": normalized,
            "model_id": self.model_id,
            "voice_settings": {
                "stability": 0.5,
                "similarity_boost": 0.75,
            },
        }

        output_path = Path(tempfile.gettempdir()) / f"tts_elevenlabs_{uuid4()}.ogg"

        try:
            with httpx.stream(
                "POST", url, headers=headers, json=payload, timeout=60.0
            ) as response:
                response.raise_for_status()
                with output_path.open("wb") as f:
                    for chunk in response.iter_bytes():
                        f.write(chunk)
        except httpx.HTTPStatusError as exc:
            logger.error(
                "ElevenLabs API returned %s: %s",
                exc.response.status_code,
                exc.response.text[:200],
            )
            raise TTSError("ElevenLabs API error") from exc
        except httpx.HTTPError as exc:
            raise TTSError("ElevenLabs network error") from exc

        if not output_path.exists() or output_path.stat().st_size == 0:
            raise TTSError("ElevenLabs returned an empty audio response")

        logger.info("ElevenLabs TTS generated %s", output_path)
        return str(output_path)
