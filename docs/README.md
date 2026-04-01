# Project Documentation

This directory contains setup, integration, and operations documentation for the Arogya for Maternal Health project.

## Documentation Structure

- `getting-started/`
  - `prerequisites.md`: software and accounts required before setup.
  - `quickstart.md`: fastest way to run the full stack locally.
  - `environment-variables.md`: required environment variables and examples.
- `setup/`
  - `backend.md`: backend installation, migration, and run steps.
  - `frontend.md`: frontend installation and run steps.
- `integrations/`
  - `telegram.md`: Telegram bot, webhook, and local development flow.
  - `ollama.md`: local LLM setup with Ollama.
- `operations/`
  - `database-migrations.md`: Alembic migration workflow.
  - `troubleshooting.md`: common issues and fixes.
- `architecture/`
  - `overview.md`: high-level system layout and request flow.

## Recommended Reading Order

1. `getting-started/prerequisites.md`
2. `getting-started/environment-variables.md`
3. `setup/backend.md`
4. `setup/frontend.md`
5. `getting-started/quickstart.md`
6. `integrations/telegram.md` and `integrations/ollama.md`

## Project Root Layout

- `backend/`: FastAPI application, Alembic migrations, and domain features.
- `frontend/`: Next.js app (App Router) with auth and UI components.
- `docs/`: project documentation.
