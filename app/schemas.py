from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime


class SessionCreate(BaseModel):
    user_id: str = Field(..., example="user_123")


class SessionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    session_id: str
    user_id: str
    created_at: datetime


class MessageRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)


class MessageResponse(BaseModel):
    reply: str
    timestamp: datetime


class HistoryItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    role: str  # "human" or "ai"
    content: str
    timestamp: datetime
