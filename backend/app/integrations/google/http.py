from __future__ import annotations

from uuid import UUID

import httpx
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.jwt import verify_jwt
from app.db.deps import get_db
from app.services.google_oauth_service import (
    GoogleOAuthServiceError,
    build_google_auth_url_for_user,
    decode_google_oauth_state,
)
from app.services.google_token_service import upsert_google_tokens_for_user

router = APIRouter()


def _frontend_callback_url(status: str) -> str:
    return f"{settings.FRONTEND_BASE_URL.rstrip('/')}/sso-callback?status={status}"


@router.get("/auth")
def google_auth(
    token_payload: dict = Depends(verify_jwt),
) -> dict:
    user_id = str(token_payload.get("sub", "")).strip()
    if not user_id:
        raise HTTPException(status_code=401, detail="Missing user id in token")

    try:
        auth_url = build_google_auth_url_for_user(user_id)
    except GoogleOAuthServiceError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    return {"auth_url": auth_url}


@router.get("/callback")
def google_callback(
    code: str = Query(..., min_length=1),
    state: str = Query(..., min_length=1),
    db: Session = Depends(get_db),
):
    try:
        user_id_str = decode_google_oauth_state(state)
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
