
import logging
from urllib.parse import urlparse
from typing import Any

import chromadb

from app.core.config import settings

logger = logging.getLogger("mediconnect")

COLLECTION_NAME = "mediconnect_docs"
EMBEDDING_BATCH_SIZE = 64


def get_client():
    """Crée un client ChromaDB selon la configuration."""

    if settings.CHROMA_URL:
        parsed_url = urlparse(settings.CHROMA_URL)

        if not parsed_url.hostname:
            raise ValueError("CHROMA_URL invalide.")

        return chromadb.HttpClient(
            host=parsed_url.hostname,
            port=parsed_url.port or (443 if parsed_url.scheme == "https" else 80),
            ssl=parsed_url.scheme == "https",
        )

    return chromadb.PersistentClient(path=settings.CHROMA_DIR)


def get_collection():
    """Récupère ou crée la collection ChromaDB."""

    client = get_client()

    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )


def _normalize_metadata(metadata: dict[str, Any]) -> dict[str, Any]:
    """Convertit les métadonnées en types acceptés par ChromaDB."""

    normalized = {}

    for key, value in metadata.items():
        if value is None:
            continue

        if isinstance(value, (str, int, float, bool)):
            normalized[key] = value
        elif isinstance(value, (list, tuple, set)):
            normalized[key] = ", ".join(str(item) for item in value)
        else:
            normalized[key] = str(value)

    return normalized


def add_chunks(
    ids: list[str],
    texts: list[str],
    metadatas: list[dict],
) -> None:
    """
    Indexe les documents avec le même modèle d'embeddings
    que celui utilisé pour les requêtes.
    """

    if not ids:
        logger.info("Aucun chunk à indexer.")
        return

    if not (len(ids) == len(texts) == len(metadatas)):
        raise ValueError(
            "Les listes ids, texts et metadatas doivent avoir la même taille."
        )

    if any(not text.strip() for text in texts):
        raise ValueError("Les documents ne doivent pas contenir de texte vide.")

    # Import local pour éviter les imports circulaires.
    from app.ai import embeddings

    collection = get_collection()

    total_indexed = 0

    for start in range(0, len(ids), EMBEDDING_BATCH_SIZE):
        end = start + EMBEDDING_BATCH_SIZE

        batch_ids = ids[start:end]
        batch_texts = texts[start:end]
        batch_metadatas = [
            _normalize_metadata(metadata)
            for metadata in metadatas[start:end]
        ]

        # Génération des embeddings avec notre modèle multilingue.
        batch_embeddings = embeddings.embed_texts(batch_texts)

        # Upsert permet de créer ou mettre à jour les chunks.
        collection.upsert(
            ids=batch_ids,
            documents=batch_texts,
            metadatas=batch_metadatas,
            embeddings=batch_embeddings,
        )

        total_indexed += len(batch_ids)

    logger.info(
        "%d chunks indexés ou mis à jour dans ChromaDB.",
        total_indexed,
    )


def search(
    query_embedding: list[float],
    k: int = 4,
) -> list[dict]:
    """Recherche les chunks les plus proches de la question."""

    if not query_embedding:
        return []

    if k < 1:
        return []

    collection = get_collection()
    total_documents = collection.count()

    if total_documents == 0:
        logger.warning("La collection ChromaDB est vide.")
        return []

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(k, total_documents),
        include=[
            "documents",
            "metadatas",
            "distances",
        ],
    )

    documents = results.get("documents") or [[]]
    metadatas = results.get("metadatas") or [[]]
    distances = results.get("distances") or [[]]
    result_ids = results.get("ids") or [[]]

    docs = []

    for doc_id, content, metadata, distance in zip(
        result_ids[0],
        documents[0],
        metadatas[0],
        distances[0], 
    ):
        metadata = metadata or {}

        docs.append({
            "id": doc_id,
            "content": content or "",
            "source": metadata.get("source", "document"),
            "title": metadata.get("title", ""),
            "category": metadata.get("category", ""),
            "source_url": metadata.get("source_url", ""),
            "content_status": metadata.get("content_status", ""),
            "verification_note": metadata.get("verification_note", ""),
            "distance": distance,
            "metadata": metadata,
        })

    return docs


def count() -> int:
    """Retourne le nombre total de chunks indexés."""

    return get_collection().count()
