from __future__ import annotations

import json
import re

from app.llm.ollama_client import OllamaClientError, generate_response

SUPPORTED_ACTIONS = {"book_appointment"}


class ActionExtractionError(Exception):
    """Raised when action extraction cannot produce valid action JSON."""


def _extract_json_object(raw: str) -> str:
    text = raw.strip()
    if not text:
        raise ActionExtractionError("Empty extraction response")

    if text.startswith("{") and text.endswith("}"):
        return text

    match = re.search(r"\{[\s\S]*\}", text)
    if not match:
        raise ActionExtractionError("No JSON object found in extraction response")

    return match.group(0)


def extract_action(message: str) -> dict:
    prompt = (
        "Extract a structured agent action from the user message.\n"
        "Return ONLY JSON in this exact shape:\n"
        "{\n"
        '  "action": "book_appointment" | "unknown",\n'
        '  "parameters": { ... }\n'
        "}\n\n"
        "Rules:\n"
        "- Use action=book_appointment only when user asks to book/schedule an appointment.\n"
        "- Otherwise use action=unknown.\n"
        "- Always return an object for parameters (empty object if none).\n"
        "- Do not include markdown or explanations.\n\n"
        f"User message: {message.strip()}"
    )

    try:
        raw = generate_response(prompt)
    except OllamaClientError as exc:
        raise ActionExtractionError("LLM extraction call failed") from exc

    try:
        payload = json.loads(_extract_json_object(raw))
    except (json.JSONDecodeError, ActionExtractionError) as exc:
        raise ActionExtractionError("Action extraction returned invalid JSON") from exc

    if not isinstance(payload, dict):
        raise ActionExtractionError("Extraction payload must be a JSON object")

    action = payload.get("action")
    parameters = payload.get("parameters", {})

    if not isinstance(action, str) or not action.strip():
        raise ActionExtractionError("Missing valid action")
    if not isinstance(parameters, dict):
        raise ActionExtractionError("Parameters must be an object")

    normalized_action = action.strip().lower()
    if normalized_action not in SUPPORTED_ACTIONS:
        normalized_action = "unknown"

    return {
        "action": normalized_action,
        "parameters": parameters,
    }
