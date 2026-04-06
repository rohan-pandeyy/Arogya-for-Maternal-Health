from __future__ import annotations

import httpx
from pathlib import Path


class TelegramClient:
    def __init__(self, bot_token: str, api_base: str = "https://api.telegram.org") -> None:
        self._base_url = f"{api_base}/bot{bot_token}"

    def get_me(self) -> dict:
        response = httpx.get(f"{self._base_url}/getMe", timeout=10.0)
        response.raise_for_status()
        payload = response.json()
        result = payload.get("result") if isinstance(payload, dict) else None
        if not isinstance(result, dict):
            raise ValueError("Telegram getMe response is invalid")
        return result

    def send_text_message(self, chat_id: str, text: str, parse_mode: str | None = None) -> dict:
        payload = {
            "chat_id": chat_id,
            "text": text,
            "disable_web_page_preview": True,
        }
        if parse_mode:
            payload["parse_mode"] = parse_mode

        response = httpx.post(
            f"{self._base_url}/sendMessage",
            json=payload,
            timeout=10.0,
        )
        response.raise_for_status()
        return response.json()

    def send_voice_message(self, chat_id: str, voice_file_path: str, caption: str | None = None) -> dict:
        payload: dict[str, str] = {"chat_id": chat_id}
        if caption:
            payload["caption"] = caption

        with Path(voice_file_path).open("rb") as voice_file:
            response = httpx.post(
                f"{self._base_url}/sendVoice",
                data=payload,
                files={"voice": voice_file},
                timeout=60.0,
            )

        response.raise_for_status()
        return response.json()
