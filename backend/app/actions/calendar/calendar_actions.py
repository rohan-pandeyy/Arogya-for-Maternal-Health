from __future__ import annotations

from datetime import datetime, timedelta, timezone

from app.actions.calendar.google_client import GoogleCalendarClientError, get_calendar_service
from app.core.config import settings


class CalendarActionError(Exception):
    """Raised when reminder event creation fails."""


def _parse_event_datetime(value: str) -> datetime:
    normalized = value.strip()
    if normalized.endswith("Z"):
        normalized = normalized[:-1] + "+00:00"

    try:
        parsed = datetime.fromisoformat(normalized)
    except ValueError as exc:
        raise CalendarActionError("datetime must be ISO-8601 formatted") from exc

    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=timezone.utc)
    return parsed


def create_event(
    title: str,
    datetime: str,
    description: str,
    *,
    credentials: dict | None = None,
    allow_service_account_fallback: bool = False,
):
    if not title.strip():
        raise CalendarActionError("title is required")

    start_dt = _parse_event_datetime(datetime)
    end_dt = start_dt + timedelta(minutes=30)

    event_body = {
        "summary": title.strip(),
        "description": description.strip() if isinstance(description, str) else "",
        "start": {
            "dateTime": start_dt.isoformat(),
            "timeZone": "UTC",
        },
        "end": {
            "dateTime": end_dt.isoformat(),
            "timeZone": "UTC",
        },
    }

    try:
        if credentials is not None:
            service = get_calendar_service(credentials=credentials)
        elif allow_service_account_fallback:
            service = get_calendar_service()
        else:
            raise CalendarActionError("User Google credentials are required")

        created_event = (
            service.events()
            .insert(calendarId=settings.GOOGLE_CALENDAR_ID, body=event_body)
            .execute()
        )
    except GoogleCalendarClientError as exc:
        raise CalendarActionError(str(exc)) from exc
    except Exception as exc:
        raise CalendarActionError("Google Calendar API call failed") from exc

    event_link = created_event.get("htmlLink") if isinstance(created_event, dict) else None
    if not isinstance(event_link, str) or not event_link:
        event_link = ""

    return {
        "status": "success",
        "action": "create_reminder",
        "message": "Reminder created successfully.",
        "event_link": event_link,
        "event": {
            "title": title.strip(),
            "datetime": start_dt.isoformat(),
            "description": description.strip() if isinstance(description, str) else "",
        },
    }
