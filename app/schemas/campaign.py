"""
Pydantic schemas for campaign operations.
"""
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime
from app.models.campaign import CampaignStatus


class CampaignRecipientCreate(BaseModel):
    """Schema for campaign recipient."""
    recipient: str
    recipient_data: Optional[Dict[str, Any]] = None


class CampaignCreate(BaseModel):
    """Schema for creating a campaign."""
    name: str
    channel_id: int
    template_id: Optional[int] = None
    scheduled_at: Optional[datetime] = None
    recipients: List[CampaignRecipientCreate]
    metadata: Optional[Dict[str, Any]] = None


class CampaignResponse(BaseModel):
    """Schema for campaign response."""
    id: int
    name: str
    channel_id: int
    template_id: Optional[int]
    status: CampaignStatus
    scheduled_at: Optional[datetime]
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    created_at: datetime
    
    class Config:
        from_attributes = True
