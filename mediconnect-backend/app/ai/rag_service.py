import logging
from pathlib import Path

from app.core.config import settings
from app.ai import embeddings, vector_store

logger = logging.getLogger("mediconnect")

DOCUMENTS_DIR = Path(__file__).parent / "documents"
CHUNK_SIZE = 600
CHUNK_OVERLAP = 120


def _read_document(path: Path) -> str:
    if path.suffix.lower() == ".pdf":
        from pypdf import PdfReader

        reader = PdfReader(str(path))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    return path.read_text(encoding="utf-8")


def _chunk(text: str) -> list[str]:
    text = " ".join(text.split())
    chunks, start = [], 0
    while start < len(text):
        chunks.append(text[start : start + CHUNK_SIZE])
        start += CHUNK_SIZE - CHUNK_OVERLAP
    return [c for c in chunks if len(c) > 50]


def ensure_ingested():
    if not settings.AI_ENABLED:
        return
    try:
        if vector_store.count() > 0:
            return
        files = sorted(
            p for p in DOCUMENTS_DIR.iterdir() if p.suffix.lower() in (".txt", ".pdf")
        )
        if not files:
            logger.warning("Aucun document médical trouvé dans %s", DOCUMENTS_DIR)
            return
        ids, texts, metas = [], [], []
        i = 0
        for f in files:
            for chunk in _chunk(_read_document(f)):
                ids.append(f"{f.stem}-{i}")
                texts.append(chunk)
                metas.append({"source": f.name})
                i += 1
        embeddings.embed_texts(texts[:1])  # pré-charge le modèle
        vector_store.add_chunks(ids, texts, metas)
        logger.info("%d chunks ingérés depuis %d documents.", len(ids), len(files))
    except Exception as exc:
        logger.exception("Échec de l'ingestion RAG: %s", exc)


def retrieve(question: str, k: int = 4) -> list[dict]:
    if not settings.AI_ENABLED:
        return []
    try:
        q_emb = embeddings.embed_query(question)
        return vector_store.search(q_emb, k=k)
    except Exception as exc:
        logger.exception("Échec de la récupération RAG: %s", exc)
        return []
