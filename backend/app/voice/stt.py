from __future__ import annotations

from faster_whisper import WhisperModel

from app.core.config import settings


class STTError(Exception):
    """Raised when speech-to-text processing fails."""


def transcribe_audio(file_path: str) -> str:
    try:
        model = WhisperModel(settings.STT_MODEL_SIZE, device="cpu", compute_type="int8")
        segments, _ = model.transcribe(file_path)
    except Exception as exc:  # pragma: no cover - runtime dependency specific
        raise STTError("Failed to transcribe audio") from exc

    text = " ".join(segment.text.strip() for segment in segments if segment.text and segment.text.strip())
    cleaned = text.strip()
    if not cleaned:
        raise STTError("Transcription produced empty text")

    return cleaned
