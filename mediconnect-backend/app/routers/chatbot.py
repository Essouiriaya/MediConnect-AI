
import json
import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db
from app.models.models import ChatMessage, ChatSession, User
from app.schemas.schemas import (
    ChatAsk,
    ChatMessageOut,
    ChatResponse,
    ChatSessionOut,
)

logger = logging.getLogger("mediconnect")

router = APIRouter(prefix="/api/chatbot", tags=["chatbot"])


@router.post("/ask", response_model=ChatResponse)
def ask(
    payload: ChatAsk,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Envoie une question et retourne la réponse du chatbot."""

    message = payload.message.strip()

    if not message:
        raise HTTPException(
            status_code=422,
            detail="Le message ne peut pas être vide.",
        )

    # 1. Récupération ou création de la session.
    if payload.session_id:
        session = db.get(ChatSession, payload.session_id)

        if not session or session.user_id != user.id:
            raise HTTPException(
                status_code=404,
                detail="Session de chat introuvable.",
            )
    else:
        session = ChatSession(
            user_id=user.id,
            title=message[:50],
        )
        db.add(session)
        db.flush()

    # 2. Enregistrement du message utilisateur.
    user_message = ChatMessage(
        session_id=session.id,
        role="user",
        content=message,
    )

    db.add(user_message)
    db.commit()
    db.refresh(user_message)

    # 3. Récupération de l'historique précédent.
    history = (
        db.query(ChatMessage)
        .filter(
            ChatMessage.session_id == session.id,
            ChatMessage.id != user_message.id,
        )
        .order_by(ChatMessage.id.desc())
        .limit(6)
        .all()
    )

    # Remettre les messages dans l'ordre chronologique.
    history.reverse()

    # 4. Génération de la réponse IA.
    try:
        from app.ai.chatbot import get_answer

        answer, sources = get_answer(message, history)

    except Exception:
        logger.exception("Erreur lors du traitement de la question.")
        answer = (
            "Le service d'assistant IA est momentanément indisponible. "
            "Veuillez réessayer plus tard ou consulter un professionnel "
            "de santé."
        )
        sources = []

    # 5. Enregistrement de la réponse.
    assistant_message = ChatMessage(
        session_id=session.id,
        role="assistant",
        content=answer,
        sources=json.dumps(sources, ensure_ascii=False),
    )

    db.add(assistant_message)
    db.commit()

    return ChatResponse(
        session_id=session.id,
        answer=answer,
        sources=sources,
    )


@router.get("/sessions", response_model=list[ChatSessionOut])
def list_sessions(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Retourne les sessions de chat de l'utilisateur connecté."""

    sessions = (
        db.query(ChatSession)
        .filter(ChatSession.user_id == user.id)
        .order_by(ChatSession.created_at.desc())
        .all()
    )

    return sessions


@router.get(
    "/sessions/{session_id}/messages",
    response_model=list[ChatMessageOut],
)
def get_messages(
    session_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Retourne les messages d'une session appartenant à l'utilisateur."""

    session = db.get(ChatSession, session_id)

    if not session or session.user_id != user.id:
        raise HTTPException(
            status_code=404,
            detail="Session de chat introuvable.",
        )

    messages = (
        db.query(ChatMessage)
        .filter(ChatMessage.session_id == session.id)
        .order_by(ChatMessage.id.asc())
        .all()
    )

    return messages
