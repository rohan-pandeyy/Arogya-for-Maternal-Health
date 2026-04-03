from __future__ import annotations

import httpx

from app.core.config import settings

EMBEDDING_DIMENSION = 1536


class EmbedderError(Exception):
    """Raised when embeddings cannot be generated."""


def _normalize_embedding_dimension(values: list[float]) -> list[float]:
    if len(values) == EMBEDDING_DIMENSION:
        return values

    if len(values) > EMBEDDING_DIMENSION:
        return values[:EMBEDDING_DIMENSION]

    return values + [0.0] * (EMBEDDING_DIMENSION - len(values))


def get_embedding(text: str) -> list[float]:
    payload = {
        "model": settings.OLLAMA_EMBED_MODEL,
        "prompt": text,
    }

    try:
        response = httpx.post(
            f"{settings.OLLAMA_BASE_URL}/api/embeddings",
            json=payload,
            timeout=settings.OLLAMA_TIMEOUT_SECONDS,
        )
        if response.status_code == 404:
            response = httpx.post(
                f"{settings.OLLAMA_BASE_URL}/api/embed",
                json={"model": settings.OLLAMA_EMBED_MODEL, "input": text},
                timeout=settings.OLLAMA_TIMEOUT_SECONDS,
            )
    except httpx.HTTPError as exc:
        raise EmbedderError("Failed to generate embedding from Ollama") from exc

    if response.status_code >= 400:
        detail = response.text.strip()
        raise EmbedderError(f"Ollama embedding request failed ({response.status_code}): {detail}")

    data = response.json()
    embedding = None
    if isinstance(data, dict):
        if isinstance(data.get("embedding"), list):
            embedding = data.get("embedding")
        elif isinstance(data.get("embeddings"), list) and data.get("embeddings"):
            first = data["embeddings"][0]
            if isinstance(first, list):
                embedding = first

    if not isinstance(embedding, list):
        raise EmbedderError("Invalid embedding payload from Ollama")

    try:
        values = [float(item) for item in embedding]
    except (TypeError, ValueError) as exc:
        raise EmbedderError("Embedding payload includes non-numeric values") from exc

    return _normalize_embedding_dimension(values)
