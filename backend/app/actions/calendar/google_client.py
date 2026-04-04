from __future__ import annotations

from pathlib import Path
from typing import Any

from app.core.config import settings

SCOPES = ["https://www.googleapis.com/auth/calendar.events"]


class GoogleCalendarClientError(Exception):
    """Raised when Google Calendar client setup fails."""


def _import_google_modules() -> tuple[Any, Any, Any]:
    try:
        from google.oauth2.credentials import Credentials as UserCredentials
        from google.oauth2.service_account import Credentials
        from googleapiclient.discovery import build
        return UserCredentials, Credentials, build
    except Exception as exc:
        raise GoogleCalendarClientError("Google Calendar dependencies are not installed") from exc


def get_calendar_service(credentials: dict | None = None):
    UserCredentials, ServiceAccountCredentials, build = _import_google_modules()

    if credentials is not None:
        access_token = str(credentials.get("access_token", "")).strip()
        if not access_token:
            raise GoogleCalendarClientError("Missing access token for user credentials")

        user_creds = UserCredentials(
            token=access_token,
            refresh_token=credentials.get("refresh_token"),
            token_uri="https://oauth2.googleapis.com/token",
            client_id=settings.GOOGLE_CLIENT_ID or None,
            client_secret=settings.GOOGLE_CLIENT_SECRET or None,
            scopes=SCOPES,
        )
        return build("calendar", "v3", credentials=user_creds, cache_discovery=False)

    credentials_path = Path(settings.GOOGLE_CREDENTIALS_FILE)
    if not credentials_path.is_absolute():
        backend_root = Path(__file__).resolve().parents[3]
        credentials_path = backend_root / credentials_path

    if not credentials_path.exists():
        raise GoogleCalendarClientError(f"Credentials file not found at {credentials_path}")

    try:
        service_account_credentials = ServiceAccountCredentials.from_service_account_file(
            str(credentials_path), scopes=SCOPES
        )
        return build("calendar", "v3", credentials=service_account_credentials, cache_discovery=False)
    except Exception as exc:
        raise GoogleCalendarClientError("Failed to initialize Google Calendar client") from exc
