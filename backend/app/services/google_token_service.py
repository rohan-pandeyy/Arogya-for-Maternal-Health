from __future__ import annotations

from datetime import datetime, timedelta, timezone
import logging
from uuid import UUID

import httpx
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.db_models import Account

logger = logging.getLogger(__name__)


class GoogleTokenServiceError(Exception):
    """Raised when Google token operations fail."""


def _is_expired(expires_at: datetime | None) -> bool:
    if expires_at is None:
        return True
    now = datetime.now(timezone.utc)
    safe_expiry = expires_at
    if safe_expiry.tzinfo is None:
        safe_expiry = safe_expiry.replace(tzinfo=timezone.utc)
    return safe_expiry <= now + timedelta(seconds=60)


def _refresh_access_token(refresh_token: str) -> dict:
    if not settings.GOOGLE_CLIENT_ID or not settings.GOOGLE_CLIENT_SECRET:
        raise GoogleTokenServiceError("Google OAuth client configuration is missing")

    data = {
        "client_id": settings.GOOGLE_CLIENT_ID,
        "client_secret": settings.GOOGLE_CLIENT_SECRET,
        "grant_type": "refresh_token",
        "refresh_token": refresh_token,
    }

    try:
        response = httpx.post("https://oauth2.googleapis.com/token", data=data, timeout=30)
    except httpx.HTTPError as exc:
        raise GoogleTokenServiceError("Failed to refresh Google access token") from exc

    if response.status_code >= 400:
        raise GoogleTokenServiceError("Google token refresh request failed")

    payload = response.json() if response.content else {}
    if not isinstance(payload, dict) or not payload.get("access_token"):
        raise GoogleTokenServiceError("Google token refresh response is invalid")

    return payload


def _get_google_account(db: Session, user_id: UUID) -> Account | None:
    return db.execute(
        select(Account).where(Account.user_id == user_id, Account.provider == "google")
    ).scalar_one_or_none()


def upsert_google_tokens_for_user(db: Session, user_id: str, token_payload: dict) -> None:
    if not isinstance(token_payload, dict) or not token_payload.get("access_token"):
        raise GoogleTokenServiceError("Google token payload is invalid")

    try:
        parsed_user_id = UUID(user_id)
    except ValueError as exc:
        raise GoogleTokenServiceError("User id is not a valid UUID") from exc

    account = _get_google_account(db, parsed_user_id)
    if not account:
        account = Account(
            user_id=parsed_user_id,
            provider="google",
            provider_account_id=f"google:{parsed_user_id}",
        )

    account.access_token = str(token_payload.get("access_token"))
    if token_payload.get("refresh_token"):
        account.refresh_token = str(token_payload.get("refresh_token"))

    expires_in = int(token_payload.get("expires_in") or 3600)
    account.expires_at = datetime.now(timezone.utc) + timedelta(seconds=expires_in)
    account.scope = str(token_payload.get("scope") or "") or None
    account.token_type = str(token_payload.get("token_type") or "") or None
    account.id_token = str(token_payload.get("id_token") or "") or None

    db.add(account)
    db.commit()


def get_google_credentials_for_user(db: Session, user_id: str) -> dict | None:
    try:
        parsed_user_id = UUID(user_id)
    except ValueError:
        logger.info("Google credentials unavailable for non-UUID user", extra={"user_id": user_id})
        return None

    account = _get_google_account(db, parsed_user_id)
    if not account:
        return None

    if account.access_token and not _is_expired(account.expires_at):
        return {
            "access_token": account.access_token,
            "refresh_token": account.refresh_token,
            "expires_at": account.expires_at.isoformat() if account.expires_at else None,
            "scope": account.scope,
            "token_type": account.token_type,
            "id_token": account.id_token,
        }

    if not account.refresh_token:
        return None

    refreshed = _refresh_access_token(account.refresh_token)
    account.access_token = str(refreshed.get("access_token"))

    expires_in = int(refreshed.get("expires_in") or 3600)
    account.expires_at = datetime.now(timezone.utc) + timedelta(seconds=expires_in)
    account.scope = str(refreshed.get("scope") or account.scope or "") or None
    account.token_type = str(refreshed.get("token_type") or account.token_type or "") or None
    if refreshed.get("id_token"):
        account.id_token = str(refreshed.get("id_token"))

    db.add(account)
    db.commit()

    return {
        "access_token": account.access_token,
        "refresh_token": account.refresh_token,
        "expires_at": account.expires_at.isoformat() if account.expires_at else None,
        "scope": account.scope,
        "token_type": account.token_type,
        "id_token": account.id_token,
    }
