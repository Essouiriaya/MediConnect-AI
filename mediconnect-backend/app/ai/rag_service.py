
import logging
from pathlib import Path
from typing import Any

from app.core.config import settings
from app.ai import embeddings, vector_store, knowledge_base

logger = logging.getLogger("mediconnect")

DOCUMENTS_DIR = Path(__file__).parent / "documents"

CHUNK_SIZE = 600
CHUNK_OVERLAP = 120
MIN_CHUNK_LENGTH = 50


def _read_document(path: Path) -> str:
    """Lit un fichier TXT ou PDF et retourne son contenu textuel."""
    suffix = path.suffix.lower()

    if suffix == ".pdf":
        from pypdf import PdfReader

        reader = PdfReader(str(path))
        return "\n".join(page.extract_text() or "" for page in reader.pages)

    if suffix == ".txt":
        return path.read_text(encoding="utf-8")

    logger.warning("Format de document non supporté : %s", path.name)
    return ""


def _chunk(text: str) -> list[str]:
    """Découpe un document en morceaux avec chevauchement."""
    text = " ".join(text.split())

    if not text:
        return []

    chunks = []
    step = CHUNK_SIZE - CHUNK_OVERLAP

    for start in range(0, len(text), step):
        chunk = text[start : start + CHUNK_SIZE]

        if len(chunk) >= MIN_CHUNK_LENGTH:
            chunks.append(chunk)

    return chunks


def _get_knowledge_base_payload() -> dict[str, list[Any]]:
    """Prépare les fiches médicales structurées pour ChromaDB."""
    payload = knowledge_base.to_chroma_payload(chunked=True)

    metadatas = []

    for metadata in payload["metadatas"]:
        metadatas.append({
            **metadata,
            "source_type": "knowledge_base",
        })

    return {
        "ids": payload["ids"],
        "documents": payload["documents"],
        "metadatas": metadatas,
    }


def _get_external_documents_payload() -> dict[str, list[Any]]:
    """Prépare les fichiers PDF et TXT présents dans documents/."""
    ids = []
    texts = []
    metadatas = []

    if not DOCUMENTS_DIR.exists():
        logger.info(
            "Dossier documents absent : %s. "
            "Seule la Knowledge Base sera utilisée.",
            DOCUMENTS_DIR,
        )
        return {"ids": ids, "documents": texts, "metadatas": metadatas}

    files = sorted(
        path
        for path in DOCUMENTS_DIR.iterdir()
        if path.is_file() and path.suffix.lower() in (".txt", ".pdf")
    )

    for file_path in files:
        try:
            content = _read_document(file_path)

            for index, chunk in enumerate(_chunk(content)):
                ids.append(f"file::{file_path.stem}::{index:04d}")
                texts.append(chunk)
                metadatas.append({
                    "source": file_path.name,
                    "title": file_path.stem,
                    "source_type": "external_document",
                    "chunk_index": index,
                    "content_status": "document_a_verifier",
                })

        except Exception:
            logger.exception(
                "Impossible de lire le document : %s",
                file_path.name,
            )

    return {
        "ids": ids,
        "documents": texts,
        "metadatas": metadatas,
    }


def ensure_ingested() -> None:
    """Indexe la Knowledge Base et les documents externes dans ChromaDB."""
    if not settings.AI_ENABLED:
        logger.info("IA désactivée : ingestion RAG ignorée.")
        return

    try:
        kb_payload = _get_knowledge_base_payload()
        files_payload = _get_external_documents_payload()

        ids = kb_payload["ids"] + files_payload["ids"]
        texts = kb_payload["documents"] + files_payload["documents"]
        metadatas = kb_payload["metadatas"] + files_payload["metadatas"]

        if not texts:
            logger.warning("Aucun contenu à indexer.")
            return

        # Vérification de cohérence avant l'indexation.
        if not (len(ids) == len(texts) == len(metadatas)):
            raise ValueError("Les listes IDs, documents et métadonnées ont des tailles différentes.")

        # Préchargement du modèle d'embeddings.
        # L'indexation effective sera effectuée par vector_store.
        embeddings.get_model()

        vector_store.add_chunks(
            ids=ids,
            texts=texts,
            metadatas=metadatas,
        )

        logger.info(
            "Ingestion RAG terminée : %d chunks provenant de %d fiches "
            "médicales et %d documents externes.",
            len(texts),
            len(knowledge_base.get_all_documents()),
            len(files_payload["ids"]),
        )

    except Exception:
        logger.exception("Échec de l'ingestion RAG.")


def retrieve(question: str, k: int = 4) -> list[dict]:
    """Recherche les passages les plus pertinents pour une question."""
    if not settings.AI_ENABLED:
        return []

    if not question or not question.strip():
        return []

    try:
        query_embedding = embeddings.embed_query(question.strip())

        results = vector_store.search(
            query_embedding=query_embedding,
            k=k,
        )

        logger.info(
            "Recherche RAG terminée : %d résultat(s).",
            len(results),
        )

        return results

    except Exception:
        logger.exception("Échec de la récupération RAG.")
        return []
