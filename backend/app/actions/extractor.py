from __future__ import annotations

import ast
import json
import re

from app.llm.ollama_client import OllamaClientError, generate_response

SUPPORTED_ACTIONS = {"book_appointment", "create_reminder"}
ISO_DATETIME_PATTERN = r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:Z|[+-]\d{2}:\d{2})"


class ActionExtractionError(Exception):
    """Raised when action extraction cannot produce valid action JSON."""


def _looks_like_reminder_request(message: str) -> bool:
    lowered = message.lower()
    return any(term in lowered for term in ("remind", "reminder", "calendar"))


def _extract_iso_reminder_from_message(message: str) -> dict | None:
    if not _looks_like_reminder_request(message):
        return None

    dt_match = re.search(ISO_DATETIME_PATTERN, message)
    if not dt_match:
        return None

    datetime_raw = dt_match.group(0)
    title_match = re.search(r"\bto\s+(.+)$", message, flags=re.IGNORECASE)
    title = title_match.group(1).strip(" .!?\t\n\r") if title_match else "Reminder"

    return {
        "action": "create_reminder",
        "parameters": {
            "title": title or "Reminder",
            "datetime": datetime_raw,
            "description": title or "",
        },
    }


def _extract_natural_reminder_from_message(message: str) -> dict | None:
    if not _looks_like_reminder_request(message):
        return None

    # Example: "create a reminder for today at 8 to drink water"
    match = re.search(r"\bfor\s+(.+?)\s+\bto\b\s+(.+)$", message, flags=re.IGNORECASE)
    if not match:
        return None

    datetime_raw = match.group(1).strip(" .!?\t\n\r")
    title = match.group(2).strip(" .!?\t\n\r")
    if not datetime_raw or not title:
        return None

    return {
        "action": "create_reminder",
        "parameters": {
            "title": title,
            "datetime": datetime_raw,
            "description": title,
        },
    }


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
    deterministic = _extract_iso_reminder_from_message(message)
    if deterministic:
        return deterministic

    deterministic = _extract_natural_reminder_from_message(message)
    if deterministic:
        return deterministic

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
        "- Extract datetime exactly as the user says it.\n"
        "- DO NOT convert datetime to ISO format in extraction.\n"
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

        parameters["datetime"] = dt.strip()
        parameters["title"] = title.strip()
        if isinstance(description, str):
            parameters["description"] = description.strip()
        else:
            parameters["description"] = ""

    return {
        "action": normalized_action,
        "parameters": parameters,
    }
