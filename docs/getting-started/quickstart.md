# Quickstart (Local Development)

## 1. Clone and Enter Repo

```powershell
git clone <repo-url>
cd Arogya-for-Maternal-Health
```

## 2. Backend Setup

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Create `backend/.env` using `docs/getting-started/environment-variables.md`.

Run migrations:

```powershell
python -m alembic upgrade head
```

Start backend:

```powershell
uvicorn app.main:app --reload --port 8000
```

## 3. Frontend Setup

In a new terminal:

```powershell
cd frontend
npm install
npm run dev
```

Create `frontend/.env.local` using `docs/getting-started/environment-variables.md`.

## 4. Start Local LLM

In another terminal:

```powershell
ollama serve
ollama pull llama3
ollama pull nomic-embed-text
```

## 5. Ingest RAG Data

From the backend folder:

```powershell
python -m app.rag.ingest
```

Optional quick retrieval check:

```powershell
python -c "from app.rag.retrieval import retrieve_chunks; print(retrieve_chunks('warning signs during pregnancy', top_k=3))"
```

## 6. Open Applications

- Frontend: `http://localhost:3000`
- Backend API docs: `http://localhost:8000/docs`

## 7. Telegram (Optional for local)

```powershell
ngrok http 8000
```

Use the generated HTTPS URL in Telegram webhook setup. See `docs/integrations/telegram.md`.
