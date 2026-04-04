from __future__ import annotations

import base64
from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import json
import os
from secrets import token_urlsafe
from urllib.parse import urlencode
from uuid import UUID

import httpx
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.jwt import verify_jwt
from app.db.deps import get_db
from app.services.google_token_service import upsert_google_tokens_for_user

router = APIRouter()


def _urlsafe_b64encode(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).decode().rstrip("=")


def _urlsafe_b64decode(value: str) -> bytes:
    padded = value + "=" * (-len(value) % 4)
    return base64.urlsafe_b64decode(padded.encode())


def _state_secret() -> str:
    secret = os.getenv("JWT_SECRET", "")
    if not secret:
        raise HTTPException(status_code=500, detail="JWT_SECRET is not configured")
    return secret


def _encode_state(user_id: str) -> str:
    expires_at = int((datetime.now(timezone.utc) + timedelta(seconds=settings.GOOGLE_OAUTH_STATE_TTL_SECONDS)).timestamp())
    payload = {
        "uid": user_id,
        "exp": expires_at,
        "nonce": token_urlsafe(12),
    }
    payload_json = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode()
    signature = hmac.new(_state_secret().encode(), payload_json, hashlib.sha256).digest()
    return f"{_urlsafe_b64encode(payload_json)}.{_urlsafe_b64encode(signature)}"


def _decode_state(state: str) -> str:
    try:
        payload_encoded, signature_encoded = state.split(".", 1)
        payload_bytes = _urlsafe_b64decode(payload_encoded)
        signature = _urlsafe_b64decode(signature_encoded)
    except Exception as exc:
        raise HTTPException(status_code=400, detail="Invalid OAuth state") from exc

    expected_signature = hmac.new(_state_secret().encode(), payload_bytes, hashlib.sha256).digest()
    if not hmac.compare_digest(signature, expected_signature):
        raise HTTPException(status_code=400, detail="Invalid OAuth state signature")

    try:
        payload = json.loads(payload_bytes)
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=400, detail="Invalid OAuth state payload") from exc

    if not isinstance(payload, dict):
        raise HTTPException(status_code=400, detail="Invalid OAuth state payload")

    user_id = str(payload.get("uid", "")).strip()
    exp = int(payload.get("exp") or 0)
    now_ts = int(datetime.now(timezone.utc).timestamp())

    if not user_id or exp <= now_ts:
        raise HTTPException(status_code=400, detail="OAuth state is expired")

    return user_id


def _frontend_callback_url(status: str) -> str:
    return f"{settings.FRONTEND_BASE_URL.rstrip('/')}/sso-callback?status={status}"


def _require_oauth_client_config() -> None:
    if not settings.GOOGLE_CLIENT_ID or not settings.GOOGLE_CLIENT_SECRET:
        raise HTTPException(status_code=503, detail="Google OAuth is not configured")


@router.get("/auth")
def google_auth(
    token_payload: dict = Depends(verify_jwt),
) -> dict:
    _require_oauth_client_config()

    user_id = str(token_payload.get("sub", "")).strip()
    if not user_id:
        raise HTTPException(status_code=401, detail="Missing user id in token")

    state = _encode_state(user_id)

    params = {
        "client_id": settings.GOOGLE_CLIENT_ID,
        "redirect_uri": settings.GOOGLE_OAUTH_REDIRECT_URI,
        "response_type": "code",
        "scope": settings.GOOGLE_OAUTH_SCOPE,
        "access_type": "offline",
        "prompt": "consent",
        "state": state,
    }

    auth_url = f"https://accounts.google.com/o/oauth2/v2/auth?{urlencode(params)}"
    return {"auth_url": auth_url}


@router.get("/callback")
def google_callback(
    code: str = Query(..., min_length=1),
    state: str = Query(..., min_length=1),
    db: Session = Depends(get_db),
):
    _require_oauth_client_config()

    try:
        user_id_str = _decode_state(state)
        UUID(user_id_str)

        token_response = httpx.post(
            "https://oauth2.googleapis.com/token",
            data={
                "code": code,
                "client_id": settings.GOOGLE_CLIENT_ID,
                "client_secret": settings.GOOGLE_CLIENT_SECRET,
                "redirect_uri": settings.GOOGLE_OAUTH_REDIRECT_URI,
                "grant_type": "authorization_code",
            },
            timeout=30,
        )
        token_response.raise_for_status()

        token_payload = token_response.json() if token_response.content else {}
        upsert_google_tokens_for_user(db, user_id_str, token_payload)
    except Exception:
        db.rollback()
        return RedirectResponse(url=_frontend_callback_url("error"), status_code=302)

    return RedirectResponse(url=_frontend_callback_url("success"), status_code=302)
