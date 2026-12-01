import logging

import httpx

from app.ai.rag_service import retrieve
from app.core.config import settings

logger = logging.getLogger("mediconnect")

FALLBACK_MESSAGE = (
    "Le service d'assistant IA est momentanément indisponible. "
    "Pour toute question de santé, consultez un médecin ou un pharmacien. "
    "En cas d'urgence, contactez le 15 (SAMU), le 18 (pompiers) ou le 112."
)

EMERGENCY_KEYWORDS = [
    "urgence", "chest pain", "douleur thoracique", "crise cardiaque",
    "difficulté à respirer", "essoufflement sévère", "perte de connaissance",
    "saignement abondant", "empoisonnement", "suicide", "avc", "paralysie",
    "malaise brutal", "convulsion",
]

URGENCY_NOTICE = (
    "⚠️ Les symptômes que vous décrivez peuvent nécessiter une prise en charge "
    "urgente. Contactez immédiatement le 15 (SAMU), le 18 (pompiers) ou le 112, "
    "ou rendez-vous aux urgences les plus proches.\n\n"
)

SYSTEM_PROMPT = """Tu es MediBot, l'assistant d'information sanitaire de MediConnect AI.
Règles impératives :
1. Tu n'es PAS un médecin : ne pose jamais de diagnostic définitif.
2. Ne prescris jamais de médicament ni de dosage personnalisé.
3. Ne dis jamais d'arrêter un traitement prescrit.
4. Donne uniquement des informations éducatives générales en français.
5. Si les informations récupérées sont insuffisantes, dis-le clairement.
6. Oriente vers la spécialité médicale appropriée quand c'est pertinent.
7. Cite les sources entre crochets, ex: [source: nom_du_document].
8. Termine en rappelant qu'une consultation médicale reste nécessaire pour un avis personnalisé."""


def _detect_emergency(question: str) -> bool:
    q = question.lower()
    return any(k in q for k in EMERGENCY_KEYWORDS)


def _call_ollama(prompt: str) -> str:
    response = httpx.post(
        f"{settings.OLLAMA_URL}/api/generate",
        json={"model": settings.OLLAMA_MODEL, "prompt": prompt, "stream": False},
        timeout=120,
    )
    response.raise_for_status()
    return response.json().get("response", "")


def _call_openai(prompt: str) -> str:
    response = httpx.post(
        f"{settings.OPENAI_BASE_URL}/chat/completions",
        headers={"Authorization": f"Bearer {settings.OPENAI_API_KEY}"},
        json={
            "model": settings.OPENAI_MODEL,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.2,
        },
        timeout=90,
    )
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]


def _call_llm(prompt: str) -> str:
    if settings.LLM_PROVIDER == "ollama":
        return _call_ollama(prompt)
    if settings.LLM_PROVIDER == "openai" and settings.OPENAI_API_KEY:
        return _call_openai(prompt)
    raise RuntimeError("Aucun fournisseur LLM configuré.")


def get_answer(question: str, history: list) -> tuple[str, list[str]]:
    sources: list[str] = []

    if not settings.AI_ENABLED or settings.LLM_PROVIDER == "none":
        return FALLBACK_MESSAGE, sources

    docs = retrieve(question)
    sources = [d["source"] for d in docs]

    context = "\n\n".join(f"[{d['source']}]\n{d['content']}" for d in docs)
    if not context:
        context = "Aucun document de référence pertinent n'a été trouvé."

    history_text = "\n".join(f"{m.role}: {m.content}" for m in history[-6:-1])

    prompt = (
        f"{SYSTEM_PROMPT}\n\n"
        f"Documents de référence récupérés :\n{context}\n\n"
        f"Historique récent :\n{history_text}\n\n"
        f"Question du patient : {question}\n\n"
        f"Réponds en français, de façon claire et prudente."
    )

    try:
        answer = _call_llm(prompt).strip()
        if not answer:
            return FALLBACK_MESSAGE, sources
    except Exception as exc:
        logger.exception("LLM indisponible: %s", exc)
        return FALLBACK_MESSAGE, sources

    if _detect_emergency(question):
        answer = URGENCY_NOTICE + answer

    return answer, sources
