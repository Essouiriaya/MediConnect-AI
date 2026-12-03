import logging

logger = logging.getLogger("mediconnect")

_model = None
MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"


def get_model():
    global _model

    if _model is None:
        from sentence_transformers import SentenceTransformer

        logger.info("Chargement du modèle d'embeddings: %s", MODEL_NAME)
        _model = SentenceTransformer(MODEL_NAME)

    return _model


def embed_texts(texts: list[str]) -> list[list[float]]:
    model = get_model()
    return model.encode(texts, normalize_embeddings=True).tolist()


def embed_query(text: str) -> list[float]:
    return embed_texts([text])[0]