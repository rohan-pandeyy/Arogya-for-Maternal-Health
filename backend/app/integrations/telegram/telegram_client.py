from __future__ import annotations

import httpx


class TelegramClient:
    def __init__(self, bot_token: str, api_base: str = "https://api.telegram.org") -> None:
        self._base_url = f"{api_base}/bot{bot_token}"

    def send_text_message(self, chat_id: str, text: str, parse_mode: str = "Markdown") -> dict:
        response = httpx.post(
            f"{self._base_url}/sendMessage",
            json={
                "chat_id": chat_id,
                "text": text,
                "parse_mode": parse_mode,
                "disable_web_page_preview": True,
            },
            timeout=10.0,
        )
        response.raise_for_status()
        return response.json()
