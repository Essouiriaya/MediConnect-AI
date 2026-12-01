import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db
from app.models.models import ChatMessage, ChatSession, User
from app.schemas.schemas import ChatAsk, ChatMessageOut, ChatResponse, ChatSessionOut

router = APIRouter(prefix="/api/chatbot", tags=["chatbot"])


@router.post("/ask", response_model=ChatResponse)
def ask(
    payload: ChatAsk,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.session_id:
        session = db.get(ChatSession, payload.session_id)
        if not session or session.user_id != user.id:
            raise HTTPException(404, "Session de chat introuvable.")
    else:
        session = ChatSession(user_id=user.id, title=payload.message[:50])
        db.add(session)
        db.flush()

    db.add(ChatMessage(session_id=session.id, role="user", content=payload.message))
    db.commit()

    history = (
        db.query(ChatMessage)
        .filter(ChatMessage.session_id == session.id)
        .order_by(ChatMessage.id.desc())
        .limit(8)
        .all()
    )[::-1]

    from app.ai.chatbot import get_answer

    answer, sources = get_answer(payload.message, history)

    msg = ChatMessage(
        session_id=session.id, role="assistant", content=answer, sources=json.dumps(sources)
    )
    db.add(msg)
    db.commit()

    return ChatResponse(session_id=session.id, answer=answer, sources=sources)


@router.get("/sessions", response_model=list[ChatSessionOut])
def list_sessions(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    sessions = (
        db.query(ChatSession)
        .filter(ChatSession.user_id == user.id)
        .order_by(ChatSession.created_at.desc())
        .all()
    )
    return sessions


@router.get("/sessions/{session_id}/messages", response_model=list[ChatMessageOut])
def get_messages(
    session_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    session = db.get(ChatSession, session_id)
    if not session or session.user_id != user.id:
        raise HTTPException(404, "Session de chat introuvable.")
    return session.messages
