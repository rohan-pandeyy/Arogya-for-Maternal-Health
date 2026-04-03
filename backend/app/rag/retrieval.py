from __future__ import annotations

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.rag.embedder import EmbedderError, get_embedding


def _vector_literal(values: list[float]) -> str:
    return "[" + ",".join(f"{value:.8f}" for value in values) + "]"


def _retrieve_with_session(db: Session, query: str, top_k: int) -> list[str]:
    query_embedding = get_embedding(query)
    vector_value = _vector_literal(query_embedding)

    rows = db.execute(
        text(
            """
            SELECT content
            FROM document_chunks
            ORDER BY embedding <=> CAST(:query_embedding AS vector)
            LIMIT :top_k
            """
        ),
        {"query_embedding": vector_value, "top_k": top_k},
    ).fetchall()

    return [str(row[0]) for row in rows if row and row[0]]


def retrieve_chunks(query: str, top_k: int = 5, db: Session | None = None) -> list[str]:
    if not query.strip():
        return []

    if top_k <= 0:
        return []

    try:
        if db is not None:
            return _retrieve_with_session(db, query, top_k)

        local_db = SessionLocal()
        try:
            return _retrieve_with_session(local_db, query, top_k)
        finally:
            local_db.close()
    except EmbedderError:
        return []
