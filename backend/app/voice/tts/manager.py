"""TTS manager – selects provider at runtime and handles fallback."""

from __future__ import annotations

import logging
import os
from typing import Dict, Type

from app.voice.tts.base import TTSError, TTSProvider

logger = logging.getLogger(__name__)

# -------------------------------------------------------------------
# Provider registry – add new providers here
# -------------------------------------------------------------------
_PROVIDER_REGISTRY: Dict[str, str] = {
    "elevenlabs": "app.voice.tts.elevenlabs_tts.ElevenLabsTTS",
    "coqui": "app.voice.tts.coqui_tts.CoquiTTS",
}

_FALLBACK_KEY = "coqui"


def _import_provider(dotted_path: str) -> Type[TTSProvider]:
    """Dynamically import a provider class from its dotted module path."""
    module_path, class_name = dotted_path.rsplit(".", 1)
    import importlib

    module = importlib.import_module(module_path)
    cls = getattr(module, class_name)
    if not (isinstance(cls, type) and issubclass(cls, TTSProvider)):
        raise TypeError(f"{dotted_path} is not a TTSProvider subclass")
    return cls


class TTSManager:
    """Facade that picks the active TTS provider from ``TTS_PROVIDER`` env var.

    *   If the env var is missing or empty, defaults to ``"coqui"``.
    *   If the primary provider fails, automatically falls back to Coqui.
    *   The manager is intentionally **stateless** regarding the provider
        instance – a fresh instance is created per call so there is no
        risk of stale connections.
    """

    def __init__(self) -> None:
        self._provider_key: str = os.getenv("TTS_PROVIDER", "coqui").lower().strip()

        if self._provider_key not in _PROVIDER_REGISTRY:
            logger.warning(
                "Unknown TTS_PROVIDER '%s'; falling back to '%s'",
                self._provider_key,
                _FALLBACK_KEY,
            )
            self._provider_key = _FALLBACK_KEY

        logger.info("TTS provider configured: %s", self._provider_key)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def generate(self, text: str) -> str:
        """Generate speech, falling back to Coqui on failure.

        Returns
        -------
        str
            Absolute path to the generated audio file.

        Raises
        ------
        TTSError
            If both the primary *and* fallback provider fail.
        """
        # --- Try primary provider ---
        try:
            provider = self._build_provider(self._provider_key)
            return provider.generate(text)
        except TTSError:
            if self._provider_key == _FALLBACK_KEY:
                raise  # already using fallback – nothing else to try
            logger.warning(
                "Primary TTS provider '%s' failed; falling back to '%s'",
                self._provider_key,
                _FALLBACK_KEY,
                exc_info=True,
            )

        # --- Fallback ---
        try:
            fallback = self._build_provider(_FALLBACK_KEY)
            return fallback.generate(text)
        except TTSError:
            logger.exception("Fallback TTS provider '%s' also failed", _FALLBACK_KEY)
            raise

    # ------------------------------------------------------------------
    # Internals
    # ------------------------------------------------------------------

    @staticmethod
    def _build_provider(key: str) -> TTSProvider:
        dotted = _PROVIDER_REGISTRY[key]
        cls = _import_provider(dotted)
        return cls()


# ------------------------------------------------------------------
# Module-level singleton for convenient import
# ------------------------------------------------------------------
tts_manager = TTSManager()
