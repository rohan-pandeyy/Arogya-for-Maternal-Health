# Architecture Overview

## High-Level Components

- Frontend (`frontend/`): Next.js web app and authentication integration.
- Backend (`backend/`): FastAPI API with modular domain features.
- Database: PostgreSQL for users, conversations, messages, mappings, and content chunks.
- LLM runtime: Ollama (self-hosted local model).
- RAG subsystem: local embeddings + pgvector retrieval from `document_chunks`.
- Telegram transport: Webhook-based integration module.
- TTS subsystem: Pluggable text-to-speech with ElevenLabs (cloud) and Coqui/pyttsx3 (local) providers.

## Chat Flow (Transport Agnostic)

1. Transport handler receives user input (web or Telegram).
2. Input is converted to `ChatInput`.
3. `chat_pipeline.process_chat` runs:
   - resolve user and conversation
   - classify intent (`info_query`, `symptom_check`, `action_request`, `casual`)
   - store user message (except Telegram `/start` command)
   - route behavior by intent:
     - `info_query`: retrieve chunks + LLM
     - `symptom_check`: retrieve chunks + LLM + safety instruction
     - `action_request`: static placeholder response
     - `casual`: no retrieval + simple prompt
   - store AI message and action logs
4. Transport handler sends `ChatOutput.response_text` back to channel.

## Integration Boundaries

- Telegram-specific parsing and outbound API calls live in `app/integrations/telegram/`.
- LLM-specific logic lives in `app/llm/`.
- RAG logic lives in `app/rag/`.
- Intent routing logic lives in `app/intent/`.
- TTS provider logic lives in `app/voice/tts/`. Provider selection and fallback are handled by `TTSManager`.
- Pipeline remains reusable across channels.
