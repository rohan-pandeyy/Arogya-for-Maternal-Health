from __future__ import annotations

import json
import re

from app.llm.ollama_client import OllamaClientError, generate_response

ALLOWED_FIELDS = {
    "pregnancy_stage",
    "weeks_pregnant",
    "symptoms",
    "medical_flags",
    "preferences",
}

KNOWN_SYMPTOMS = [
    "nausea",
    "vomiting",
    "headache",
    "bleeding",
    "pain",
    "fever",
    "dizziness",
    "fatigue",
    "swelling",
]


def _extract_json_block(text: str) -> str:
    stripped = text.strip()
    if stripped.startswith("{") and stripped.endswith("}"):
        return stripped

    match = re.search(r"\{[\s\S]*\}", stripped)
    return match.group(0) if match else ""


def _normalize_updates(data: dict) -> dict:
    updates: dict = {}

    stage = data.get("pregnancy_stage")
    if isinstance(stage, str) and stage.strip():
        updates["pregnancy_stage"] = stage.strip()

    weeks = data.get("weeks_pregnant")
    if isinstance(weeks, int) and weeks >= 0:
        updates["weeks_pregnant"] = weeks

    symptoms = data.get("symptoms")
    if isinstance(symptoms, list):
        cleaned = [item.strip() for item in symptoms if isinstance(item, str) and item.strip()]
        if cleaned:
            updates["symptoms"] = cleaned

    medical_flags = data.get("medical_flags")
    if isinstance(medical_flags, list):
        cleaned_flags = [item.strip() for item in medical_flags if isinstance(item, str) and item.strip()]
        if cleaned_flags:
            updates["medical_flags"] = cleaned_flags

    preferences = data.get("preferences")
    if isinstance(preferences, dict):
        safe_preferences = {k: v for k, v in preferences.items() if isinstance(k, str)}
        if safe_preferences:
            updates["preferences"] = safe_preferences

    return updates


def extract_profile_updates(message: str) -> dict:
    if not message.strip():
        return {}

    extraction_prompt = (
        "Extract maternal health profile updates from the user's message. "
        "Return STRICT JSON ONLY with only these optional keys: "
        "pregnancy_stage (string), weeks_pregnant (integer), symptoms (array of strings), "
        "medical_flags (array of strings), preferences (object). "
        "Do not include null values. If nothing is present, return {}. "
        "Do not include markdown, explanation, or extra text. Start with '{' and end with '}'.\n\n"
        f"User message: {message}"
    )

    try:
        raw = generate_response(extraction_prompt)
    except OllamaClientError:
        return _fallback_extract(message)

    json_text = _extract_json_block(raw)
    if not json_text:
        return _fallback_extract(message)

    try:
        parsed = json.loads(json_text)
    except json.JSONDecodeError:
        return _fallback_extract(message)

    if not isinstance(parsed, dict):
        return _fallback_extract(message)

    filtered = {k: v for k, v in parsed.items() if k in ALLOWED_FIELDS}
    normalized = _normalize_updates(filtered)
    return normalized if normalized else _fallback_extract(message)


def _fallback_extract(message: str) -> dict:
    lowered = message.lower()
    updates: dict = {}

    weeks_match = re.search(r"\b(\d{1,2})\s*(weeks?|wks?)\b", lowered)
    if weeks_match:
        weeks_value = int(weeks_match.group(1))
        if 0 <= weeks_value <= 45:
            updates["weeks_pregnant"] = weeks_value

    symptoms = [symptom for symptom in KNOWN_SYMPTOMS if symptom in lowered]
    if symptoms:
        updates["symptoms"] = symptoms

    return updates
