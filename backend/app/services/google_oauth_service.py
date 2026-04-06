from __future__ import annotations

import base64
from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import json
import os
from secrets import token_urlsafe
from urllib.parse import urlencode

from app.core.config import settings


class GoogleOAuthServiceError(Exception):
    """Raised when Google OAuth URL generation or state validation fails."""


def _urlsafe_b64encode(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).decode().rstrip("=")


def _urlsafe_b64decode(value: str) -> bytes:
    padded = value + "=" * (-len(value) % 4)
    return base64.urlsafe_b64decode(padded.encode())


def _state_secret() -> str:
    secret = os.getenv("JWT_SECRET", "")
    if not secret:
        raise GoogleOAuthServiceError("JWT secret is not configured")
    return secret


def _require_oauth_client_config() -> None:
    if not settings.GOOGLE_CLIENT_ID or not settings.GOOGLE_CLIENT_SECRET:
        raise GoogleOAuthServiceError("Google OAuth is not configured")


def _normalized_scope(scope_value: str) -> str:
    normalized = " ".join(scope_value.replace(",", " ").split())
    if not normalized:
        raise GoogleOAuthServiceError("Google OAuth scope is not configured")
    return normalized


def _build_google_oauth_params(state_value: str) -> dict[str, str]:
    params = {
        "client_id": settings.GOOGLE_CLIENT_ID.strip(),
        "redirect_uri": settings.GOOGLE_OAUTH_REDIRECT_URI.strip(),
        "response_type": "code",
        "scope": _normalized_scope(settings.GOOGLE_OAUTH_SCOPE),
        "access_type": "offline",
        "prompt": "consent",
        "state": state_value,
    }

    required_keys = ("client_id", "redirect_uri", "response_type", "scope")
    missing_keys = [key for key in required_keys if not params.get(key)]
    if missing_keys:
        missing = ", ".join(missing_keys)
        raise GoogleOAuthServiceError(f"Missing required Google OAuth parameters: {missing}")

    return params


def encode_google_oauth_state(user_id: str) -> str:
    payload = {
        "uid": user_id,
        "exp": int(
            (datetime.now(timezone.utc) + timedelta(seconds=settings.GOOGLE_OAUTH_STATE_TTL_SECONDS)).timestamp()
        ),
        "nonce": token_urlsafe(12),
    }
    payload_json = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode()
    signature = hmac.new(_state_secret().encode(), payload_json, hashlib.sha256).digest()
    return f"{_urlsafe_b64encode(payload_json)}.{_urlsafe_b64encode(signature)}"


def decode_google_oauth_state(state: str) -> str:
    try:
        payload_encoded, signature_encoded = state.split(".", 1)
        payload_bytes = _urlsafe_b64decode(payload_encoded)
        signature = _urlsafe_b64decode(signature_encoded)
    except Exception as exc:
        raise GoogleOAuthServiceError("Invalid OAuth state") from exc

    expected_signature = hmac.new(_state_secret().encode(), payload_bytes, hashlib.sha256).digest()
    if not hmac.compare_digest(signature, expected_signature):
        raise GoogleOAuthServiceError("Invalid OAuth state signature")

    try:
        payload = json.loads(payload_bytes)
    except json.JSONDecodeError as exc:
        raise GoogleOAuthServiceError("Invalid OAuth state payload") from exc

    if not isinstance(payload, dict):
        raise GoogleOAuthServiceError("Invalid OAuth state payload")

    user_id = str(payload.get("uid", "")).strip()
    exp = int(payload.get("exp") or 0)
    now_ts = int(datetime.now(timezone.utc).timestamp())

    if not user_id or exp <= now_ts:
        raise GoogleOAuthServiceError("OAuth state is expired")

    return user_id


def build_google_auth_url_for_user(user_id: str) -> str:
    _require_oauth_client_config()

    if not user_id.strip():
        raise GoogleOAuthServiceError("User id is required")

    state = encode_google_oauth_state(user_id.strip())
    params = _build_google_oauth_params(state)
    auth_url = f"https://accounts.google.com/o/oauth2/v2/auth?{urlencode(params)}"
    print("OAuth params:", params)
    print("Generated OAuth URL:", auth_url)
    return auth_url
