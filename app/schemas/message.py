"""
Pydantic schemas for message operations.
"""
from pydantic import BaseModel, EmailStr
from typing import Optional, Dict, Any
from datetime import datetime
from app.models.message import MessageStatus


class MessageCreate(BaseModel):
    """Schema for creating a message."""
    channel_id: int
    recipient: str
    subject: Optional[str] = None
    body: str
    metadata: Optional[Dict[str, Any]] = None


class MessageResponse(BaseModel):
    """Schema for message response."""
    id: int
    channel_id: int
    recipient: str
    subject: Optional[str]
    body: str
    status: MessageStatus
    external_message_id: Optional[str]
    error_message: Optional[str]
    sent_at: Optional[datetime]
    delivered_at: Optional[datetime]
    created_at: datetime
    
    class Config:
        from_attributes = True


class MessageListResponse(BaseModel):
    """Schema for message list response."""
    messages: list[MessageResponse]
    total: int
    limit: int
    offset: int
