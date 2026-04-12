from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone

from app.actions.calendar import CalendarActionError, create_event
from app.core.config import settings

logger = logging.getLogger(__name__)


SAFE_UNKNOWN_ACTION_MESSAGE = (
    "I understood you want me to perform an action, but I cannot execute that request yet. "
    "I can still help with guidance if you describe what you need."
)
REMINDER_FALLBACK_MESSAGE = (
    "I could not create the reminder right now. "
    "Please try again in a moment or share the reminder details again."
)


def _mock_book_appointment(params: dict, user_id: str) -> dict:
    preferred_date = params.get("date") or params.get("preferred_date")
    preferred_time = params.get("time") or params.get("preferred_time")
    doctor = params.get("doctor") or params.get("doctor_name")

    if not preferred_date or not preferred_time:
        fallback_slot = datetime.now(timezone.utc) + timedelta(days=1)
        preferred_date = preferred_date or fallback_slot.strftime("%Y-%m-%d")
        preferred_time = preferred_time or "10:00"

    booking_reference = f"APT-{user_id[:8]}-{preferred_date.replace('-', '')}-{preferred_time.replace(':', '')}"

    result = {
        "status": "success",
        "action": "book_appointment",
        "message": "Appointment booked successfully.",
        "booking_reference": booking_reference,
        "appointment": {
            "date": preferred_date,
            "time": preferred_time,
            "doctor": doctor or "Next available doctor",
        },
    }

    logger.info(
        "Action executed",
        extra={
            "action": "book_appointment",
            "parameters": params,
            "result": result,
        },
    )

    return result


def execute_action(action: str, params: dict, context: dict):
    normalized_action = (action or "").strip().lower()
    safe_context = context or {}
    user_id = str(safe_context.get("user_id", "system"))
    source = str(safe_context.get("source", "web"))
    google_credentials = safe_context.get("google_credentials")
    google_auth_url = str(safe_context.get("google_auth_url", "")).strip()

    if normalized_action == "book_appointment":
        return _mock_book_appointment(params or {}, user_id)

    if normalized_action == "create_reminder":
        safe_params = params or {}
        title = str(safe_params.get("title", "")).strip()
        description = str(safe_params.get("description", "")).strip()
        raw_datetimes = safe_params.get("datetimes")
        datetimes = [str(item).strip() for item in raw_datetimes] if isinstance(raw_datetimes, list) else []

        if not google_credentials:
            return {
                "status": "requires_auth",
                "action": "create_reminder",
                "requires_google_auth": True,
                "auth_url": google_auth_url or "/api/v1/integrations/google/auth",
                "message": "Please connect your Google account to create reminders in your calendar.",
            }

        if not datetimes:
            return {
                "status": "failed",
                "action": "create_reminder",
                "message": "I couldn't understand the schedule for this reminder.",
            }

        try:
            created_events: list[dict] = []
            for datetime_value in datetimes:
                event_result = create_event(
                    title=title,
                    datetime=datetime_value,
                    description=description,
                    credentials=google_credentials if isinstance(google_credentials, dict) else None,
                    allow_service_account_fallback=(
                        not isinstance(google_credentials, dict)
                        and settings.GOOGLE_ALLOW_SERVICE_ACCOUNT_FALLBACK
                    ),
                )
                created_events.append(event_result)

            primary_event = created_events[0]
            result = {
                "status": "success",
                "action": "create_reminder",
                "message": "Reminder schedule created successfully.",
                "created_count": len(created_events),
                "events": [event.get("event", {}) for event in created_events],
                "event_links": [event.get("event_link", "") for event in created_events],
                "event": primary_event.get("event", {}),
                "event_link": primary_event.get("event_link", ""),
            }
            logger.info(
                "Action executed",
                extra={
                    "action": "create_reminder",
                    "parameters": safe_params,
                    "result": result,
                },
            )
            return result
        except CalendarActionError:
            logger.error(
                "Reminder creation failed",
                extra={
                    "action": "create_reminder",
                    "parameters": safe_params,
                },
                exc_info=True,
            )
            return {
                "status": "failed",
                "action": "create_reminder",
                "message": REMINDER_FALLBACK_MESSAGE,
            }

    result = {
        "status": "unknown_action",
        "action": normalized_action or "unknown",
        "message": SAFE_UNKNOWN_ACTION_MESSAGE,
    }

    logger.info(
        "Unknown action requested",
        extra={
            "action": normalized_action or "unknown",
            "parameters": params or {},
            "result": result,
        },
    )
    return result
