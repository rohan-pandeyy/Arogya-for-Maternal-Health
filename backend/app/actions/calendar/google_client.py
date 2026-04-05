from __future__ import annotations

from pathlib import Path

from app.core.config import settings

SCOPES = ["https://www.googleapis.com/auth/calendar.events"]


class GoogleCalendarClientError(Exception):
    """Raised when Google Calendar client setup fails."""


def get_calendar_service():
    try:
        from google.oauth2.service_account import Credentials
        from googleapiclient.discovery import build
    except Exception as exc:
        raise GoogleCalendarClientError("Google Calendar dependencies are not installed") from exc

    credentials_path = Path(settings.GOOGLE_CREDENTIALS_FILE)
    if not credentials_path.is_absolute():
        backend_root = Path(__file__).resolve().parents[3]
        credentials_path = backend_root / credentials_path

    if not credentials_path.exists():
        raise GoogleCalendarClientError(f"Credentials file not found at {credentials_path}")

    try:
        credentials = Credentials.from_service_account_file(str(credentials_path), scopes=SCOPES)
        return build("calendar", "v3", credentials=credentials, cache_discovery=False)
    except Exception as exc:
        raise GoogleCalendarClientError("Failed to initialize Google Calendar client") from exc
