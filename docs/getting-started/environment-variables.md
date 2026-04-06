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

TTS_PROVIDER=coqui
ELEVENLABS_API_KEY=
ELEVENLABS_VOICE_ID=21m00Tcm4TlvDq8ikWAM
ELEVENLABS_MODEL_ID=eleven_monolingual_v1
```

Notes:

- `LLM_PROVIDER` currently supports `ollama`.
- `OLLAMA_MODEL` must match a pulled model in Ollama.
- `OLLAMA_EMBED_MODEL` must match a pulled embedding model (recommended: `nomic-embed-text`).
- `TELEGRAM_WEBHOOK_SECRET` is optional but recommended for production.
- `GOOGLE_CREDENTIALS_FILE` should point to your service account key file.
- `GOOGLE_CALENDAR_ID` can be `primary` or a specific shared calendar ID.
- `TTS_PROVIDER` selects the voice synthesis backend: `"coqui"` (local/offline, default) or `"elevenlabs"` (cloud). See `integrations/tts.md`.
- `ELEVENLABS_API_KEY` is required only when `TTS_PROVIDER=elevenlabs`.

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
