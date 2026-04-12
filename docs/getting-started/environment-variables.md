# Environment Variables

This project uses separate env files for backend and frontend.

## Backend (`backend/.env`)

Required:

```env
PROJECT_ENV=development
DATABASE_URL=postgresql+psycopg2://postgres:postgres@localhost:5432/arogya
JWT_SECRET=replace-with-secure-value

LLM_PROVIDER=ollama
OLLAMA_MODEL=llama3
OLLAMA_EMBED_MODEL=nomic-embed-text
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_TIMEOUT_SECONDS=30

TELEGRAM_BOT_TOKEN=replace-with-bot-token
TELEGRAM_API_BASE=https://api.telegram.org
TELEGRAM_WEBHOOK_SECRET=
TELEGRAM_FALLBACK_MESSAGE=I can only process text messages right now. Please send a text message.

GOOGLE_CREDENTIALS_FILE=credentials.json
GOOGLE_CALENDAR_ID=primary
GOOGLE_CLIENT_ID=
GOOGLE_CLIENT_SECRET=
GOOGLE_OAUTH_REDIRECT_URI=http://localhost:8000/api/v1/integrations/google/callback
GOOGLE_OAUTH_SCOPE=https://www.googleapis.com/auth/calendar.events
GOOGLE_OAUTH_STATE_TTL_SECONDS=900
FRONTEND_BASE_URL=http://localhost:3000
GOOGLE_ALLOW_SERVICE_ACCOUNT_FALLBACK=false
```

Notes:

- `LLM_PROVIDER` currently supports `ollama`.
- `OLLAMA_MODEL` must match a pulled model in Ollama.
- `OLLAMA_EMBED_MODEL` must match a pulled embedding model (recommended: `nomic-embed-text`).
- `TELEGRAM_WEBHOOK_SECRET` is optional but recommended for production.
- `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET` are required for user-side Google OAuth.
- `GOOGLE_OAUTH_REDIRECT_URI` must exactly match your Google OAuth client redirect URI.
- `FRONTEND_BASE_URL` is used for post-auth callback redirection.
- `GOOGLE_CALENDAR_ID` can be `primary` or a specific shared calendar ID.
- Keep `GOOGLE_ALLOW_SERVICE_ACCOUNT_FALLBACK=false` for user OAuth local development.
- `GOOGLE_CREDENTIALS_FILE` is only needed when service-account fallback is enabled.

## Frontend (`frontend/.env` or `frontend/.env.local`)

Required:

```env
NEXT_PUBLIC_BASE_URL=http://localhost:3000
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
JWT_SECRET=use-same-or-compatible-secret

BETTER_AUTH_URL=http://localhost:3000
BETTER_AUTH_SECRET=replace-with-better-auth-secret
DATABASE_URL=postgresql://user:password@host:5432/dbname
```

Potentially required depending on auth provider setup:

```env
GITHUB_CLIENT_ID=
GITHUB_CLIENT_SECRET=
GOOGLE_CLIENT_ID=
GOOGLE_CLIENT_SECRET=
```

## Security Guidance

- Never commit real secrets to source control.
- Rotate Telegram bot tokens if exposed.
- Use separate credentials per environment (`dev`, `staging`, `prod`).
