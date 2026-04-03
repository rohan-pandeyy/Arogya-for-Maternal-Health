# RAG Integration (PostgreSQL + pgvector + Ollama Embeddings)

## Purpose

Ground chat responses using retrieved context from ingested documents.

## Components

- Chunking: `app/rag/chunker.py`
- Embedding generation: `app/rag/embedder.py`
- Ingestion script: `app/rag/ingest.py`
- Retrieval: `app/rag/retrieval.py`
- Prompt grounding: `app/llm/prompt_builder.py`
- Pipeline integration: `app/services/chat_pipeline.py`

## Data Source

Place `.txt` files in the project-level `data/` directory.

Example:

- `data/maternal_health_basics.txt`

## Required Environment Variables

In `backend/.env`:

```env
LLM_PROVIDER=ollama
OLLAMA_MODEL=llama3
OLLAMA_EMBED_MODEL=nomic-embed-text
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_TIMEOUT_SECONDS=30
```

## One-Time Setup

```powershell
ollama serve
ollama pull llama3
ollama pull nomic-embed-text
```

Apply latest migrations:

```powershell
cd backend
python -m alembic upgrade head
```

## Ingest Documents

```powershell
cd backend
python -m app.rag.ingest
```

Expected output:

- `Inserted <N> chunks`

## Test Retrieval

```powershell
cd backend
python -c "from app.rag.retrieval import retrieve_chunks; print(retrieve_chunks('warning signs during pregnancy', top_k=3))"
```

If retrieval returns chunks, RAG is active.

## Runtime Behavior in Chat

1. User message arrives.
2. Query embedding is generated.
3. Top-k similar chunks are retrieved from `document_chunks`.
4. Retrieved chunks are injected into prompt context.
5. Ollama generates answer grounded by retrieved context.

Prompt rule includes:

- `Only answer using the provided context. If unsure, say you don't know.`

## Notes

- Keep implementation minimal: plain text ingestion + vector search.
- Re-run ingestion whenever source files in `data/` are updated.
- Ingestion replaces existing chunks per source file for idempotent updates.
