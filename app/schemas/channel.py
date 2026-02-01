"""
Pydantic schemas for channel operations.
"""
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime
from app.models.channel import ChannelType


class ChannelCredentialCreate(BaseModel):
    """Schema for creating channel credentials."""
    credential_key: str
    credential_value: str  # Will be encrypted before storage


class ChannelCreate(BaseModel):
    """Schema for creating a channel."""
    name: str
    channel_type: ChannelType
    description: Optional[str] = None
    credentials: List[ChannelCredentialCreate]
    is_active: bool = True


class ChannelResponse(BaseModel):
    """Schema for channel response."""
    id: int
    name: str
    channel_type: ChannelType
    is_active: bool
    description: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class ChannelTestResponse(BaseModel):
    """Schema for channel test response."""
    success: bool
    message: Optional[str] = None
    data: Optional[Dict[str, Any]] = None
