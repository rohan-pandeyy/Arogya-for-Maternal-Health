# Google Calendar Integration

This guide covers user-side Google OAuth setup for local development so reminders can be created in each signed-in user's own Google Calendar.

## Scope

- Local development setup
- User OAuth flow (recommended)
- Telegram and web chat behavior
- Troubleshooting for local callback/auth issues

## Architecture Summary

- Primary mode: user OAuth tokens stored per user in the accounts table
- Optional fallback: service account mode for testing/system events only

## Prerequisites

- Google Cloud project access
- Permission to configure OAuth consent screen and OAuth client credentials
- Backend running locally
- Frontend running locally (if testing web flow)
- Ngrok running for backend if testing from Telegram/mobile browser

## Step 1: Configure Google Cloud OAuth

1. Open Google Cloud Console.
2. Select or create a project.
3. Enable Google Calendar API for the project.
4. Configure OAuth consent screen.
5. Create OAuth client credentials (Web application).
6. Add authorized redirect URI matching your backend callback endpoint.

Recommended redirect URI patterns:

- Web-only local testing on same machine:
	- http://localhost:8000/api/v1/integrations/google/callback
- Telegram/mobile testing (recommended):
	- https://<your-ngrok-host>/api/v1/integrations/google/callback

If OAuth is opened on a phone from Telegram, localhost callback will not work on phone. Use ngrok redirect URI for that case.

## Step 2: Configure Local Backend Environment

Set these values in backend/.env:

```env
GOOGLE_CLIENT_ID=your-google-oauth-client-id
GOOGLE_CLIENT_SECRET=your-google-oauth-client-secret
GOOGLE_OAUTH_REDIRECT_URI=http://localhost:8000/api/v1/integrations/google/callback
GOOGLE_OAUTH_SCOPE=https://www.googleapis.com/auth/calendar.events
GOOGLE_OAUTH_STATE_TTL_SECONDS=900
FRONTEND_BASE_URL=http://localhost:3000

# calendar target when creating events
GOOGLE_CALENDAR_ID=primary

# keep false for user-side OAuth local development
GOOGLE_ALLOW_SERVICE_ACCOUNT_FALLBACK=false
```

For Telegram/mobile testing with ngrok, set GOOGLE_OAUTH_REDIRECT_URI to your ngrok callback URL and restart backend.

## Step 3: Run Local Services

1. Start backend on port 8000.
2. Start frontend on port 3000.
3. Start ngrok for backend when testing Telegram/mobile:
	 - ngrok http 8000
4. Confirm backend is reachable through ngrok URL.

## Step 4: Connect Google Account (User Side)

Web chat flow:

1. Send reminder request.
2. Backend returns requires_google_auth and auth URL.
3. Frontend redirects user to Google consent.
4. Google redirects to backend callback.
5. Backend stores/updates tokens in accounts table.
6. Frontend callback page shows success and returns user to app.

Telegram flow:

1. Send reminder request.
2. Bot replies with connect URL.
3. Open URL, complete Google consent.
4. Retry reminder message.

## Step 5: Verify Setup

1. Request a reminder in chat.
2. Confirm connect flow appears if user is not connected.
3. Complete OAuth consent.
4. Retry reminder request.
5. Confirm event appears in Google Calendar.

## Optional Service Account Fallback

Service account mode is optional and should stay disabled for user-side local OAuth testing.

To enable fallback intentionally:

1. Set GOOGLE_ALLOW_SERVICE_ACCOUNT_FALLBACK=true.
2. Provide GOOGLE_CREDENTIALS_FILE path.
3. Restart backend.

Keep this off by default so user OAuth behavior is tested correctly.

## Security Requirements

- Never commit secrets to source control.
- Keep backend/credentials.json ignored if used.
- Do not log access tokens or refresh tokens.
- Use separate OAuth credentials for dev and production.

## Troubleshooting

### OAuth URL opens but callback fails with redirect_uri_mismatch

Cause:

- GOOGLE_OAUTH_REDIRECT_URI does not exactly match the URI configured in Google OAuth client.

Fix:

1. Copy exact callback URL from backend env.
2. Add same exact URI in Google OAuth client settings.
3. Restart backend.

### OAuth works on desktop but fails from Telegram on phone

Cause:

- Callback uses localhost which is not reachable from phone browser.

Fix:

1. Use ngrok callback URL in GOOGLE_OAUTH_REDIRECT_URI.
2. Add same ngrok URI to Google OAuth client allowed redirect URIs.
3. Restart backend.

### Google consent succeeds but reminders still do not create events

Cause:

- Tokens not stored for the current user, or wrong user identity in request path.

Fix:

1. Confirm callback endpoint is reached (backend logs).
2. Confirm request identity uses user id from JWT/Telegram mapping.
3. Retry reminder request after successful callback.

### 403 accessNotConfigured

Cause:

- Google Calendar API is not enabled in the same project as OAuth client.

Fix:

1. Enable Google Calendar API.
2. Wait a few minutes for propagation.
3. Retry.

### Reminder asks for auth repeatedly after successful consent

Cause:

- Consent may not have returned refresh token or callback env mismatch prevented update.

Fix:

1. Ensure prompt=consent is used in OAuth URL.
2. Verify callback and token exchange succeed in backend logs.
3. Reconnect once after fixing redirect URI/config.

### No module named google.oauth2

Cause:

- Google packages not installed in active backend virtual environment.

Fix:

1. Activate backend virtual environment.
2. Install backend requirements.
3. Restart backend.
