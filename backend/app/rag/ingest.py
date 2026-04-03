from __future__ import annotations

from pathlib import Path
from uuid import uuid4

from sqlalchemy import select

from app.db.session import SessionLocal
from app.models.db_models import Document, DocumentChunk
from app.rag.chunker import chunk_text
from app.rag.embedder import EmbedderError, get_embedding


def ingest_data_directory(data_dir: Path | None = None) -> int:
    repo_root = Path(__file__).resolve().parents[3]
    target_dir = data_dir or (repo_root / "data")

    if not target_dir.exists() or not target_dir.is_dir():
        return 0

    text_files = sorted(target_dir.rglob("*.txt"))
    if not text_files:
        return 0

    inserted_chunks = 0

    db = SessionLocal()
    try:
        for file_path in text_files:
            content = file_path.read_text(encoding="utf-8", errors="ignore").strip()
            if not content:
                continue

            source = str(file_path.relative_to(repo_root)).replace("\\", "/")

            existing_docs = db.execute(
                select(Document).where(Document.source == source)
            ).scalars().all()
            for existing in existing_docs:
                db.delete(existing)
            db.flush()

            document = Document(
                id=uuid4(),
                title=file_path.stem,
                content=content,
                source=source,
            )
            db.add(document)
            db.flush()

            chunks = chunk_text(content)
            for index, chunk in enumerate(chunks):
                try:
                    embedding = get_embedding(chunk)
                except EmbedderError as exc:
                    raise RuntimeError(f"Embedding failed for {source} chunk {index}: {exc}") from exc

                db.add(
                    DocumentChunk(
                        id=uuid4(),
                        document_id=document.id,
                        content=chunk,
                        embedding=embedding,
                        metadata_={"source": source, "chunk_index": index},
                    )
                )
                inserted_chunks += 1

        db.commit()
        return inserted_chunks
    finally:
        db.close()


if __name__ == "__main__":
    total = ingest_data_directory()
    print(f"Inserted {total} chunks")
