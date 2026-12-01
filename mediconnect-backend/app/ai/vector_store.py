import chromadb

from app.core.config import settings


def get_collection():
    if settings.CHROMA_URL:
        host = settings.CHROMA_URL.replace("http://", "").replace("https://", "")
        h, p = host.split(":")
        client = chromadb.HttpClient(host=h, port=int(p))
    else:
        client = chromadb.PersistentClient(path=settings.CHROMA_DIR)
    return client.get_or_create_collection(
        name="mediconnect_docs",
        metadata={"hnsw:space": "cosine"},
    )


def add_chunks(ids: list[str], texts: list[str], metadatas: list[dict]):
    collection = get_collection()
    collection.add(ids=ids, documents=texts, metadatas=metadatas)


def search(query_embedding: list[float], k: int = 4) -> list[dict]:
    collection = get_collection()
    results = collection.query(
        query_embeddings=[query_embedding], n_results=k,
        include=["documents", "metadatas", "distances"],
    )
    docs = []
    if results["documents"]:
        for text, meta in zip(results["documents"][0], results["metadatas"][0]):
            docs.append({"content": text, "source": meta.get("source", "document")})
    return docs


def count() -> int:
    return get_collection().count()
