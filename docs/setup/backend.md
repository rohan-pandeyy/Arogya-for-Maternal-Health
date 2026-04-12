# Backend Setup

## Stack

- FastAPI
- SQLAlchemy
- Alembic
- PostgreSQL

## Install

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Configuration

Create and populate `backend/.env`.

Minimum required keys:

- `DATABASE_URL`
- `JWT_SECRET`
- `LLM_PROVIDER`
- `OLLAMA_MODEL`
- `OLLAMA_BASE_URL`

For reminder creation with Google Calendar (user-side OAuth), also set:

- `GOOGLE_CLIENT_ID`
- `GOOGLE_CLIENT_SECRET`
- `GOOGLE_OAUTH_REDIRECT_URI`
- `FRONTEND_BASE_URL`
- `GOOGLE_CALENDAR_ID`

Optional (service account fallback/testing only):

- `GOOGLE_ALLOW_SERVICE_ACCOUNT_FALLBACK`
- `GOOGLE_CREDENTIALS_FILE`

Refer to `docs/integrations/google-calendar.md` for full setup and troubleshooting.

## Database Migration

```powershell
python -m alembic upgrade head
```

Check migration state:

```powershell
python -m alembic current
python -m alembic history --verbose
```

## Run API

```powershell
uvicorn app.main:app --reload --port 8000
```

## Useful Endpoints

- Health: `GET /api/v1/health`
- Chat process: `POST /api/v1/chat/process`
- Telegram webhook: `POST /api/v1/integrations/telegram/webhook`
- Telegram bot link: `GET /api/v1/integrations/telegram/bot-link`

## Validation Commands

```powershell
python -m compileall app
```
