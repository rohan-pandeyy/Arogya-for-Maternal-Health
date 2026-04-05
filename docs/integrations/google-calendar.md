# Google Calendar Integration

This guide covers setup and troubleshooting for reminder creation through Google Calendar.

## Scope

- Setup only
- Environment and credential requirements
- Common operational issues and fixes

## Prerequisites

- Access to a Google Cloud project
- Permission to manage APIs and service accounts in that project
- Backend environment configured and running

## Setup Checklist

1. Create or select a Google Cloud project.
2. Enable Google Calendar API for that project.
3. Create a service account in the same project.
4. Generate a JSON key for the service account.
5. Save the key file as `backend/credentials.json` (or use another path and set it in env).
6. Share the target Google Calendar with the service account email.
7. Set required environment variables in `backend/.env`.
8. Restart the backend process.

## Required Backend Environment Variables

Add these values to `backend/.env`:

```env
GOOGLE_CREDENTIALS_FILE=credentials.json
GOOGLE_CALENDAR_ID=primary
```

Notes:

- `GOOGLE_CREDENTIALS_FILE` can be relative to `backend/` or an absolute path.
- `GOOGLE_CALENDAR_ID` can be `primary` or a specific shared calendar ID.

## Calendar Access Model

Using a service account means the calendar owner must explicitly share the calendar with the service account email.

- For `primary`, the service account must have access to that calendar identity.
- For team or shared calendars, use the calendar ID and grant at least event edit permissions.

## Security Requirements

- Do not commit credentials to source control.
- Keep `backend/credentials.json` in `.gitignore`.
- Rotate service account keys if exposed.
- Use separate service accounts or keys for development and production.

## Verification Steps

1. Confirm backend starts without dependency errors.
2. Trigger a reminder request through your normal chat flow.
3. Confirm a success response includes an event link.
4. Open the link and verify event details in Google Calendar.

## Troubleshooting

### Error: No module named google.oauth2

Cause:

- Google client dependencies are not installed in the active backend virtual environment.

Fix:

1. Activate the backend virtual environment.
2. Install dependencies from `backend/requirements.txt`.
3. Restart backend.

### Error: Credentials file not found

Cause:

- `GOOGLE_CREDENTIALS_FILE` points to a missing file or wrong path.

Fix:

1. Verify the credentials file exists.
2. Verify env value matches the file location.
3. Restart backend after env changes.

### Error: 403 accessNotConfigured

Cause:

- Google Calendar API is disabled in the Google Cloud project used by the key.

Fix:

1. Enable Google Calendar API in that project.
2. Wait a few minutes for propagation.
3. Retry the request.

### Error: 403 insufficientPermissions or Forbidden

Cause:

- Service account lacks access to the selected calendar.

Fix:

1. Share the calendar with the service account email.
2. Grant event edit permission.
3. Verify `GOOGLE_CALENDAR_ID` is correct.

### Error: Event created in unexpected calendar

Cause:

- Wrong `GOOGLE_CALENDAR_ID` value.

Fix:

1. Set the intended calendar ID in env.
2. Restart backend.
3. Retry and validate with returned event link.

### Reminder request falls back with generic failure message

Cause:

- Setup issue remains in dependencies, credentials, API enablement, or calendar sharing.

Fix:

1. Check backend logs for the first Google-related exception.
2. Resolve based on the matching troubleshooting section above.
3. Retry the reminder request.
