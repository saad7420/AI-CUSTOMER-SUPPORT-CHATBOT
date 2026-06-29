from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from sqlalchemy.orm import Session

from datetime import datetime

import uuid


from app.database import get_db

from app.models import (
    ChatSession,
    Message
)


from app.schemas import (
    SessionCreate,
    SessionResponse,
    MessageRequest,
    MessageResponse,
    HistoryItem
)


from app.service import generate_reply



router = APIRouter()



@router.post(
    "/sessions",
    response_model=SessionResponse,
    status_code=201
)
def create_session(
    payload: SessionCreate,
    db: Session = Depends(get_db)
):

    session_id = str(uuid.uuid4())

    session = ChatSession(
        session_id=session_id,
        user_id=payload.user_id
    )

    db.add(session)
    db.commit()
    db.refresh(session)

    return session




@router.post(
    "/sessions/{session_id}/messages",
    response_model=MessageResponse
)
def send_message(

    session_id: str,

    payload: MessageRequest,

    db: Session = Depends(get_db)

):

    session = db.query(
        ChatSession
    ).filter(
        ChatSession.session_id == session_id
    ).first()


    if not session:

        raise HTTPException(
            404,
            "Session not found"
        )


    # ── FIX: save the user message FIRST so it is included in history ──
    db.add(
        Message(
            session_id=session_id,
            role="human",
            content=payload.message
        )
    )
    db.commit()

    # Build history (all messages including the one just saved)
    prior_messages = (
        db.query(Message)
        .filter(Message.session_id == session_id)
        .order_by(Message.timestamp)
        .all()
    )

    history = [
        {"role": m.role, "content": m.content}
        for m in prior_messages
    ]

    # ── FIX: pass history to generate_reply ──
    reply = generate_reply(session_id, payload.message, history)

    db.add(
        Message(
            session_id=session_id,
            role="ai",
            content=reply
        )
    )

    db.commit()


    return {
        "reply": reply,
        "timestamp": datetime.utcnow()
    }




@router.get(
    "/sessions/{session_id}/history",
    response_model=list[HistoryItem]
)
def history(

    session_id: str,

    db: Session = Depends(get_db)

):

    messages = db.query(
        Message
    ).filter(
        Message.session_id == session_id
    ).order_by(
        Message.timestamp
    ).all()

    return messages
