# Ollama Integration (Local LLM)

## Purpose

Use a self-hosted local model for AI responses without paid APIs.

## Configuration

Set in `backend/.env`:

```env
LLM_PROVIDER=ollama
OLLAMA_MODEL=llama3 # or any model of choice
OLLAMA_EMBED_MODEL=nomic-embed-text
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_TIMEOUT_SECONDS=30
```

## Start Ollama

```powershell
ollama serve
ollama pull llama3
ollama pull nomic-embed-text
```

## Quick Health Test

```powershell
curl.exe http://localhost:11434/api/generate -d "{\"model\":\"llama3\",\"prompt\":\"Hello\",\"stream\":false}"
```

## Backend Modules

- `app/llm/ollama_client.py`
- `app/llm/prompt_builder.py`
- `app/rag/embedder.py`
- `app/rag/retrieval.py`

## Runtime Behavior

- Pipeline builds structured prompt with memory, context chunks, and recent messages.
- Client sends request to Ollama generate API (`/api/generate`).
- RAG embedder sends request to Ollama embeddings API (`/api/embeddings`, fallback `/api/embed`).
- On error/timeout, pipeline sends graceful fallback response.
- Logging includes prompt length, model, and response latency.
