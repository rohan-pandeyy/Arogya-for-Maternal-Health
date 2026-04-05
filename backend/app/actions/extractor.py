from __future__ import annotations

import ast
import json
import re
from datetime import datetime

from app.llm.ollama_client import OllamaClientError, generate_response

SUPPORTED_ACTIONS = {"book_appointment", "create_reminder"}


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


def _normalize_iso_datetime(value: str) -> str:
    normalized = value.strip()
    if normalized.endswith("Z"):
        normalized = normalized[:-1] + "+00:00"

    try:
        parsed = datetime.fromisoformat(normalized)
    except ValueError as exc:
        raise ActionExtractionError("Invalid ISO datetime for create_reminder") from exc

    return parsed.isoformat()


def _parse_payload(raw: str) -> dict:
    json_blob = _extract_json_object(raw)
    try:
        payload = json.loads(json_blob)
    except json.JSONDecodeError:
        # Some models return Python-style dicts. Accept that shape as a fallback.
        try:
            payload = ast.literal_eval(json_blob)
        except (SyntaxError, ValueError) as exc:
            raise ActionExtractionError("Action extraction returned invalid JSON") from exc

    if not isinstance(payload, dict):
        raise ActionExtractionError("Extraction payload must be a JSON object")
    return payload


def extract_action(message: str) -> dict:
    prompt = (
        "Extract a structured agent action from the user message.\n"
        "Return ONLY JSON in this exact shape:\n"
        "{\n"
        '  "action": "book_appointment" | "create_reminder" | "unknown",\n'
        '  "parameters": { ... }\n'
        "}\n\n"
        "Rules:\n"
        "- Use action=book_appointment only when user asks to book/schedule an appointment.\n"
        "- Use action=create_reminder when user asks to create a reminder/calendar event.\n"
        "- For create_reminder, parameters must include title, datetime, description.\n"
        "- datetime MUST be an ISO-8601 datetime string (example: 2026-04-08T09:30:00+05:30).\n"
        "- Otherwise use action=unknown.\n"
        "- Always return an object for parameters (empty object if none).\n"
        "- Do not include markdown or explanations.\n\n"
        f"User message: {message.strip()}"
    )

    try:
        raw = generate_response(prompt)
    except OllamaClientError as exc:
        raise ActionExtractionError("LLM extraction call failed") from exc

    payload = _parse_payload(raw)

    action = payload.get("action")
    parameters = payload.get("parameters", {})

    if not isinstance(action, str) or not action.strip():
        raise ActionExtractionError("Missing valid action")
    if not isinstance(parameters, dict):
        raise ActionExtractionError("Parameters must be an object")

    normalized_action = action.strip().lower()
    if normalized_action not in SUPPORTED_ACTIONS:
        normalized_action = "unknown"

    if normalized_action == "create_reminder":
        title = parameters.get("title")
        dt = parameters.get("datetime")
        description = parameters.get("description")

        if not isinstance(title, str) or not title.strip():
            raise ActionExtractionError("create_reminder requires a non-empty title")
        if not isinstance(dt, str) or not dt.strip():
            raise ActionExtractionError("create_reminder requires a datetime")

        parameters["datetime"] = _normalize_iso_datetime(dt)
        parameters["title"] = title.strip()
        if isinstance(description, str):
            parameters["description"] = description.strip()
        else:
            parameters["description"] = ""

    return {
        "action": normalized_action,
        "parameters": parameters,
    }
