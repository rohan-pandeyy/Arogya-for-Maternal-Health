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


def _looks_like_recurring_request(message: str) -> bool:
    lowered = message.lower()
    recurring_terms = (" every ", "daily", "weekly", "monthly")
    return any(term in f" {lowered} " for term in recurring_terms)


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
            "description": title or "",
            "schedule": {
                "type": "single",
                "datetime": datetime_raw,
            },
        },
    }


def _extract_natural_reminder_from_message(message: str) -> dict | None:
    if not _looks_like_reminder_request(message):
        return None
    if _looks_like_recurring_request(message):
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
            "description": title,
            "schedule": {
                "type": "single",
                "datetime": datetime_raw,
            },
        },
    }


def _extract_recurring_reminder_from_message(message: str) -> dict | None:
    if not _looks_like_reminder_request(message):
        return None
    if not _looks_like_recurring_request(message):
        return None

    lowered = message.lower()
    frequency = "daily"
    day_of_week: str | None = None

    weekday_match = re.search(
        r"\bevery\s+(monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b",
        lowered,
    )
    if weekday_match:
        frequency = "weekly"
        day_of_week = weekday_match.group(1)
    elif "weekly" in lowered:
        frequency = "weekly"
    elif "monthly" in lowered:
        frequency = "monthly"

    time_match = re.search(r"\bat\s+([0-9]{1,2}(?::[0-9]{2})?\s*(?:am|pm)?)\b", message, re.IGNORECASE)
    time_text = time_match.group(1).strip() if time_match else "9am"

    count: int | None = None
    days_match = re.search(r"\bfor\s+(\d+)\s+days?\b", lowered)
    if days_match:
        count = int(days_match.group(1))

    weeks_match = re.search(r"\bfor\s+(\d+)\s+weeks?\b", lowered)
    if weeks_match:
        week_count = int(weeks_match.group(1))
        count = week_count if frequency == "weekly" else week_count * 7

    if count is None and re.search(r"\bfor\s+(a|one)\s+week\b", lowered):
        count = 1 if frequency == "weekly" else 7

    title_match = re.search(r"\bto\s+(.+)$", message, flags=re.IGNORECASE)
    if not title_match:
        title_match = re.search(r"\bremind me to\s+(.+)$", message, flags=re.IGNORECASE)
    title = title_match.group(1).strip(" .!?\t\n\r") if title_match else "Reminder"

    schedule: dict[str, object] = {
        "type": "recurring",
        "frequency": frequency,
        "time": time_text,
        "start_date": "today",
    }
    if count is not None:
        schedule["count"] = count
    if day_of_week:
        schedule["day_of_week"] = day_of_week

    return {
        "action": "create_reminder",
        "parameters": {
            "title": title,
            "description": title,
            "schedule": schedule,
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

    deterministic = _extract_recurring_reminder_from_message(message)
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
        "- For create_reminder, parameters must include title, description, and schedule object.\n"
        "- schedule fields: type ('single'|'recurring'), datetime (single), or frequency/time/start_date/count/end_date/day_of_week (recurring).\n"
        "- If user mentions repetition, extract schedule.type='recurring'.\n"
        "- Extract datetime/schedule values exactly as user says them.\n"
        "- DO NOT convert datetime or dates to ISO format in extraction.\n"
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
        description = parameters.get("description")
        schedule = parameters.get("schedule")

        if not isinstance(title, str) or not title.strip():
            title = "Reminder"
        if not isinstance(schedule, dict):
            legacy_datetime = parameters.get("datetime")
            if isinstance(legacy_datetime, str) and legacy_datetime.strip():
                schedule = {"type": "single", "datetime": legacy_datetime.strip()}
            else:
                raise ActionExtractionError("create_reminder requires a schedule")

        schedule_type = str(schedule.get("type", "single")).strip().lower() or "single"
        if schedule_type not in {"single", "recurring"}:
            schedule_type = "single"

        if schedule_type == "single":
            schedule_datetime = schedule.get("datetime") or parameters.get("datetime")
            if not isinstance(schedule_datetime, str) or not schedule_datetime.strip():
                raise ActionExtractionError("single reminder schedule requires datetime")
            schedule = {
                "type": "single",
                "datetime": schedule_datetime.strip(),
            }
        else:
            frequency = str(schedule.get("frequency", "daily")).strip().lower() or "daily"
            recurring_schedule = {
                "type": "recurring",
                "frequency": frequency,
                "time": str(schedule.get("time", "")).strip(),
                "start_date": str(schedule.get("start_date", "today")).strip() or "today",
            }
            count_value = schedule.get("count")
            if count_value not in (None, ""):
                try:
                    recurring_schedule["count"] = int(count_value)
                except (TypeError, ValueError):
                    pass

            end_date_value = schedule.get("end_date")
            if isinstance(end_date_value, str) and end_date_value.strip():
                recurring_schedule["end_date"] = end_date_value.strip()

            day_of_week = schedule.get("day_of_week")
            if isinstance(day_of_week, str) and day_of_week.strip():
                recurring_schedule["day_of_week"] = day_of_week.strip().lower()

            schedule = recurring_schedule

        parameters["title"] = title.strip()
        if isinstance(description, str):
            parameters["description"] = description.strip()
        else:
            parameters["description"] = parameters["title"]
        parameters["schedule"] = schedule
        parameters.pop("datetime", None)

    return {
        "action": normalized_action,
        "parameters": parameters,
    }
