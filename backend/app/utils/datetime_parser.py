from __future__ import annotations

from datetime import datetime, timedelta
import re
from zoneinfo import ZoneInfo

import dateparser
from dateparser.search import search_dates


class DateTimeParseError(Exception):
    """Raised when reminder datetime cannot be parsed."""


_DEFAULT_TIMEZONE = "Asia/Kolkata"
_WEEKDAY_INDEX = {
    "monday": 0,
    "tuesday": 1,
    "wednesday": 2,
    "thursday": 3,
    "friday": 4,
    "saturday": 5,
    "sunday": 6,
}


def _parser_settings(relative_base: datetime) -> dict:
    return {
        "PREFER_DATES_FROM": "future",
        "TIMEZONE": _DEFAULT_TIMEZONE,
        "RETURN_AS_TIMEZONE_AWARE": True,
        "RELATIVE_BASE": relative_base,
    }


def _preprocess_datetime_text(dt_str: str) -> str:
    text = " ".join(dt_str.strip().split())
    text = re.sub(r"\bday after tomorrow\b", "in 2 days", text, flags=re.IGNORECASE)
    text = re.sub(r"\bevening\b", "6pm", text, flags=re.IGNORECASE)
    text = re.sub(r"\bmorning\b", "9am", text, flags=re.IGNORECASE)
    text = re.sub(r"\bafternoon\b", "3pm", text, flags=re.IGNORECASE)
    text = re.sub(r"\bnight\b", "9pm", text, flags=re.IGNORECASE)
    return text


def _parse_with_ambiguous_hour(text: str, relative_base: datetime) -> datetime | None:
    pattern = r"\bat\s+(\d{1,2})(?::(\d{2}))?\s*(am|pm)?\b"
    match = re.search(pattern, text, flags=re.IGNORECASE)
    if not match:
        return None

    hour = int(match.group(1))
    minute = int(match.group(2) or 0)
    meridiem = (match.group(3) or "").lower()
    if meridiem:
        return None
    if hour < 1 or hour > 12:
        return None

    date_context = re.sub(pattern, "", text, count=1, flags=re.IGNORECASE).strip(" ,")
    base_for_date = dateparser.parse(date_context, settings=_parser_settings(relative_base)) if date_context else relative_base
    if not isinstance(base_for_date, datetime):
        base_for_date = relative_base

    date_part = base_for_date.date()
    am_hour = 0 if hour == 12 else hour
    pm_hour = 12 if hour == 12 else hour + 12

    am_candidate = datetime(
        date_part.year,
        date_part.month,
        date_part.day,
        am_hour,
        minute,
        tzinfo=relative_base.tzinfo,
    )
    pm_candidate = datetime(
        date_part.year,
        date_part.month,
        date_part.day,
        pm_hour,
        minute,
        tzinfo=relative_base.tzinfo,
    )

    candidates = [am_candidate, pm_candidate]
    future_candidates = [candidate for candidate in candidates if candidate > relative_base]
    if future_candidates:
        return min(future_candidates)

    return min(candidate + timedelta(days=1) for candidate in candidates)


def _has_explicit_time(text: str) -> bool:
    checks = (
        r"\b\d{1,2}:\d{2}\b",
        r"\b\d{1,2}\s*(am|pm)\b",
        r"\bat\s+\d{1,2}\b",
        r"\bin\s+\d+\s+(hour|hours|minute|minutes)\b",
        r"\bnoon\b",
        r"\bmidnight\b",
    )
    lowered = text.lower()
    return any(re.search(pattern, lowered) for pattern in checks)


def _parse_next_weekday(text: str, relative_base: datetime) -> datetime | None:
    match = re.search(r"\bnext\s+(monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b", text, re.IGNORECASE)
    if not match:
        return None

    weekday_name = match.group(1).lower()
    target_weekday = _WEEKDAY_INDEX[weekday_name]
    days_ahead = (target_weekday - relative_base.weekday()) % 7
    if days_ahead == 0:
        days_ahead = 7

    base_date = relative_base.replace(hour=9, minute=0, second=0, microsecond=0)
    candidate = base_date + timedelta(days=days_ahead)

    time_match = re.search(r"\bat\s+([^,]+)$", text, re.IGNORECASE)
    if time_match:
        parsed_time = dateparser.parse(time_match.group(1), settings=_parser_settings(relative_base))
        if isinstance(parsed_time, datetime):
            candidate = candidate.replace(hour=parsed_time.hour, minute=parsed_time.minute)

    return candidate


def parse_natural_datetime(dt_str: str) -> str:
    base = datetime.now(ZoneInfo(_DEFAULT_TIMEZONE))
    cleaned = _preprocess_datetime_text(dt_str)

    parsed = _parse_with_ambiguous_hour(cleaned, base)
    if isinstance(parsed, datetime):
        return parsed.isoformat()

    parsed = dateparser.parse(cleaned, settings=_parser_settings(base))
    if not isinstance(parsed, datetime):
        matches = search_dates(cleaned, settings=_parser_settings(base)) or []
        parsed = matches[0][1] if matches else None

    if not isinstance(parsed, datetime):
        parsed = _parse_next_weekday(cleaned, base)

    if not isinstance(parsed, datetime):
        raise DateTimeParseError(f"Could not parse datetime: {dt_str}")

    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=ZoneInfo(_DEFAULT_TIMEZONE))

    if not _has_explicit_time(cleaned):
        parsed = parsed.replace(hour=9, minute=0, second=0, microsecond=0)

    return parsed.isoformat()
