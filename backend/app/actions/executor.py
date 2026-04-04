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

    if normalized_action == "book_appointment":
        return _mock_book_appointment(params or {}, user_id)

    if normalized_action == "create_reminder":
        safe_params = params or {}
        title = str(safe_params.get("title", "")).strip()
        datetime_value = str(safe_params.get("datetime", "")).strip()
        description = str(safe_params.get("description", "")).strip()

        if not google_credentials and source == "web":
            return {
                "status": "requires_auth",
                "action": "create_reminder",
                "requires_google_auth": True,
                "auth_url": "/api/v1/integrations/google/auth",
                "message": "Please connect your Google account to create reminders in your calendar.",
            }

        if not google_credentials and not settings.GOOGLE_ALLOW_SERVICE_ACCOUNT_FALLBACK:
            return {
                "status": "failed",
                "action": "create_reminder",
                "message": REMINDER_FALLBACK_MESSAGE,
            }

        try:
            result = create_event(
                title=title,
                datetime=datetime_value,
                description=description,
                credentials=google_credentials if isinstance(google_credentials, dict) else None,
                allow_service_account_fallback=(
                    not isinstance(google_credentials, dict)
                    and settings.GOOGLE_ALLOW_SERVICE_ACCOUNT_FALLBACK
                ),
            )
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
