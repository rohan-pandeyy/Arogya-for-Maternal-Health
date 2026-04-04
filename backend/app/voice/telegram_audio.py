from __future__ import annotations

import tempfile
from pathlib import Path

import httpx

from app.core.config import settings


class TelegramAudioError(Exception):
    """Raised when Telegram voice file operations fail."""


def download_voice_file(file_id: str) -> str:
    base = settings.TELEGRAM_API_BASE.rstrip("/")
    token = settings.TELEGRAM_BOT_TOKEN
    if not token:
        raise TelegramAudioError("Telegram bot token is not configured")

    get_file_url = f"{base}/bot{token}/getFile"
    try:
        file_response = httpx.get(get_file_url, params={"file_id": file_id}, timeout=20.0)
    except httpx.HTTPError as exc:
        raise TelegramAudioError("Failed to request Telegram file metadata") from exc

    if file_response.status_code >= 400:
        raise TelegramAudioError(f"Telegram getFile failed: {file_response.text}")

    payload = file_response.json()
    result = payload.get("result") if isinstance(payload, dict) else None
    file_path = result.get("file_path") if isinstance(result, dict) else None
    if not isinstance(file_path, str) or not file_path:
        raise TelegramAudioError("Telegram file path is missing")

    download_url = f"{base}/file/bot{token}/{file_path}"
    suffix = Path(file_path).suffix or ".ogg"
    target = Path(tempfile.gettempdir()) / f"telegram_voice_{file_id}{suffix}"

    try:
        with httpx.stream("GET", download_url, timeout=30.0) as response:
            response.raise_for_status()
            with target.open("wb") as output:
                for chunk in response.iter_bytes():
                    output.write(chunk)
    except httpx.HTTPError as exc:
        raise TelegramAudioError("Failed to download Telegram voice file") from exc

    return str(target)
