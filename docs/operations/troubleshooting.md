# Troubleshooting

## Telegram messages not appearing in DB

Checks:

1. `getWebhookInfo` has a non-empty URL.
2. ngrok tunnel is running and URL matches Telegram webhook.
3. Backend is reachable on `/api/v1/integrations/telegram/webhook`.
4. `TELEGRAM_BOT_TOKEN` is valid in backend env.

## Placeholder or fallback response instead of LLM output

Checks:

1. `LLM_PROVIDER=ollama`.
2. Ollama server is running (`ollama serve`).
3. model exists (`ollama pull llama3`).
4. `OLLAMA_MODEL` matches pulled model name.
5. backend can reach `OLLAMA_BASE_URL`.

## Alembic says tables/types already exist

Cause:

- DB has schema objects but Alembic revision state is missing/out of sync.

Fix approach:

1. Inspect current objects and revision state.
2. Use `python -m alembic stamp <revision>` carefully.
3. Upgrade to head after stamping.

## Frontend cannot open Telegram bot link

Checks:

1. `NEXT_PUBLIC_API_URL` points to backend base.
2. Backend `GET /api/v1/integrations/telegram/bot-link` returns URL.
3. Backend has valid `TELEGRAM_BOT_TOKEN`.

## Typecheck errors in frontend auth route

If `session.user.role` type is missing, align Better Auth user type with route expectations or guard optional fields before use.
