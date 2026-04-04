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

## Intent routing looks wrong

Checks:

1. Verify `app/intent/classifier.py` returns only allowed intents.
2. Confirm model is available in Ollama (`ollama list`).
3. Ensure classification prompt is not returning extra explanation text.
4. Check pipeline logs for detected `intent` and `message`.
5. If classifier output is invalid, system defaults to `info_query` by design.

Quick check:

```powershell
cd backend
python -c "from app.intent.classifier import classify_intent; print(classify_intent('I am having bleeding and headache'))"
```

## Ingestion inserts 0 chunks

Checks:

1. `data/` directory exists at project root.
2. `.txt` files are present and non-empty.
3. `OLLAMA_EMBED_MODEL` is installed (`ollama pull nomic-embed-text`).
4. ingestion command is run from `backend/`: `python -m app.rag.ingest`.

## Embedding errors during ingestion/retrieval

Typical error:

- `model "nomic-embed-text" not found, try pulling it first`

Fix:

1. `ollama pull nomic-embed-text`
2. verify model in `ollama list`
3. re-run ingestion and retrieval check

## Retrieval returns empty list

Checks:

1. `document_chunks` table has rows.
2. embeddings are non-null and dimension-compatible.
3. query text is non-empty.
4. DB migration for `document_chunks.created_at` is applied.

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
