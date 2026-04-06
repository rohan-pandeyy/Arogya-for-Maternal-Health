"""Abstract base class for TTS providers."""

from __future__ import annotations

from abc import ABC, abstractmethod


class TTSError(Exception):
    """Raised when text-to-speech generation fails."""


class TTSProvider(ABC):
    """Contract that every TTS backend must fulfil.

    Subclasses implement ``generate`` which accepts plain text and returns the
    absolute path to an audio file (OGG format preferred for Telegram
    compatibility).
    """

    @abstractmethod
    def generate(self, text: str) -> str:
        """Synthesise *text* into speech and persist the result.

        Parameters
        ----------
        text:
            The text to convert to speech.

        Returns
        -------
        str
            Absolute filesystem path to the generated audio file.

        Raises
        ------
        TTSError
            If generation fails for any reason.
        """
