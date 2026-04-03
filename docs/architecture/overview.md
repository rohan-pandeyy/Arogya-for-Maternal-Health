# Architecture Overview

## High-Level Components

- Frontend (`frontend/`): Next.js web app and authentication integration.
- Backend (`backend/`): FastAPI API with modular domain features.
- Database: PostgreSQL for users, conversations, messages, mappings, and content chunks.
- LLM runtime: Ollama (self-hosted local model).
- RAG subsystem: local embeddings + pgvector retrieval from `document_chunks`.
- Telegram transport: Webhook-based integration module.

## Chat Flow (Transport Agnostic)

1. Transport handler receives user input (web or Telegram).
2. Input is converted to `ChatInput`.
3. `chat_pipeline.process_chat` runs:
   - resolve user and conversation
   - store user message (except Telegram `/start` command)
   - retrieve top relevant document chunks using vector search
   - build memory/context and grounded prompt
   - generate AI response (Ollama)
   - store AI message and action logs
4. Transport handler sends `ChatOutput.response_text` back to channel.

## Integration Boundaries

- Telegram-specific parsing and outbound API calls live in `app/integrations/telegram/`.
- LLM-specific logic lives in `app/llm/`.
- RAG logic lives in `app/rag/`.
- Pipeline remains reusable across channels.
