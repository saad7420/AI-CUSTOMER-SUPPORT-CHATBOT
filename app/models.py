from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime

from app.database import Base


class ChatSession(Base):

    __tablename__ = "sessions"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    session_id = Column(
        String,
        unique=True,
        index=True
    )

    user_id = Column(
        String,
        index=True
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )



class Message(Base):

    __tablename__ = "messages"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    session_id = Column(
        String,
        index=True
    )

    role = Column(
        String
    )

    content = Column(
        Text
    )

    timestamp = Column(
        DateTime,
        default=datetime.utcnow
    )
