from __future__ import annotations

import httpx

from app.core.config import settings


class OllamaClientError(Exception):
    """Raised when Ollama request fails or returns an invalid payload."""


def generate_response(prompt: str) -> str:
    payload = {
        "model": settings.OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
    }

    try:
        response = httpx.post(
            f"{settings.OLLAMA_BASE_URL}/api/generate",
            json=payload,
            timeout=settings.OLLAMA_TIMEOUT_SECONDS,
        )
    except httpx.HTTPError as exc:
        raise OllamaClientError("Failed to connect to Ollama") from exc

    if response.status_code >= 400:
        detail = ""
        try:
            body = response.json()
            if isinstance(body, dict):
                detail = str(body.get("error", ""))
        except ValueError:
            detail = response.text
        message = f"Ollama returned {response.status_code}"
        if detail:
            message = f"{message}: {detail}"
        raise OllamaClientError(message)

    data = response.json()
    text = data.get("response") if isinstance(data, dict) else None
    if not isinstance(text, str):
        raise OllamaClientError("Invalid Ollama response payload")

    return text.strip()
