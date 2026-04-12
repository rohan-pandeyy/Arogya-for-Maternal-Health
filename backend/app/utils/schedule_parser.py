from __future__ import annotations

from datetime import datetime, timedelta
import re
from zoneinfo import ZoneInfo

from app.utils.datetime_parser import DateTimeParseError, parse_natural_datetime


class ScheduleParseError(Exception):
    """Raised when a schedule payload cannot be expanded into concrete datetimes."""


_WEEKDAY_INDEX = {
    "monday": 0,
    "tuesday": 1,
    "wednesday": 2,
    "thursday": 3,
    "friday": 4,
    "saturday": 5,
    "sunday": 6,
}

_DEFAULT_TIMEZONE = ZoneInfo("Asia/Kolkata")


def _to_datetime(iso_value: str) -> datetime:
    try:
        parsed = datetime.fromisoformat(iso_value)
    except ValueError as exc:
        raise ScheduleParseError("Could not parse ISO datetime") from exc

    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=_DEFAULT_TIMEZONE)
    return parsed


def _parse_text_to_datetime(text: str) -> datetime:
    try:
        return _to_datetime(parse_natural_datetime(text))
    except DateTimeParseError as exc:
        raise ScheduleParseError(str(exc)) from exc


def _daily_occurrences(start: datetime, count: int) -> list[str]:
    return [(start + timedelta(days=i)).isoformat() for i in range(count)]


def _compose_schedule_datetime_text(start_date: str, time_text: str) -> str:
    cleaned_time = time_text.strip()
    if cleaned_time and cleaned_time.lower() not in {"noon", "midnight"}:
        if re.match(r"^\d{1,2}(?::\d{2})?$", cleaned_time):
            cleaned_time = f"at {cleaned_time}"
    return f"{start_date.strip()} {cleaned_time}".strip()


def _weekly_occurrences(start: datetime, count: int, day_of_week: str | None) -> list[str]:
    if day_of_week:
        target = _WEEKDAY_INDEX.get(day_of_week.strip().lower())
        if target is None:
            raise ScheduleParseError("Invalid day_of_week in recurring schedule")

        days_ahead = (target - start.weekday()) % 7
        start = start + timedelta(days=days_ahead)

    return [(start + timedelta(weeks=i)).isoformat() for i in range(count)]


def _count_from_schedule(schedule: dict, *, frequency: str) -> int:
    count_raw = schedule.get("count")
    if count_raw not in (None, ""):
        try:
            parsed_count = int(count_raw)
            if parsed_count > 0:
                return parsed_count
        except (TypeError, ValueError):
            pass

    end_date = schedule.get("end_date")
    if isinstance(end_date, str) and end_date.strip():
        end_dt = _parse_text_to_datetime(end_date.strip())
        start_text = _compose_schedule_datetime_text(
            str(schedule.get("start_date", "today")),
            str(schedule.get("time", "")),
        )
        start_dt = _parse_text_to_datetime(start_text)
        if end_dt < start_dt:
            return 1
        span_days = (end_dt.date() - start_dt.date()).days
        if frequency == "weekly":
            return max(1, (span_days // 7) + 1)
        return max(1, span_days + 1)

    # If user didn't specify duration, use a short practical default window.
    return 4 if frequency == "weekly" else 7


def expand_schedule(schedule: dict) -> list[str]:
    if not isinstance(schedule, dict):
        raise ScheduleParseError("Schedule payload is missing")

    schedule_type = str(schedule.get("type", "single")).strip().lower() or "single"

    if schedule_type == "single":
        datetime_text = schedule.get("datetime")
        if not isinstance(datetime_text, str) or not datetime_text.strip():
            raise ScheduleParseError("Single schedule requires datetime")
        return [parse_natural_datetime(datetime_text.strip())]

    if schedule_type != "recurring":
        raise ScheduleParseError("Unsupported schedule type")

    frequency = str(schedule.get("frequency", "daily")).strip().lower() or "daily"
    time_text = str(schedule.get("time", "")).strip()
    start_date_text = str(schedule.get("start_date", "today")).strip() or "today"

    start_text = _compose_schedule_datetime_text(start_date_text, time_text)
    start_dt = _parse_text_to_datetime(start_text)
    count = _count_from_schedule(schedule, frequency=frequency)

    if frequency == "weekly":
        day_of_week = schedule.get("day_of_week")
        if not isinstance(day_of_week, str):
            day_of_week = None
        return _weekly_occurrences(start_dt, count, day_of_week)

    if frequency in {"daily", "everyday", "every_day"}:
        return _daily_occurrences(start_dt, count)

    if frequency == "monthly":
        # Lightweight monthly behavior: 30-day approximation for now.
        return [(start_dt + timedelta(days=30 * i)).isoformat() for i in range(count)]

    raise ScheduleParseError("Unsupported recurring frequency")
