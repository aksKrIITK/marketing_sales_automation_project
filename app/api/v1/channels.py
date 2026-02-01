"""
Channel management routes.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.db.session import get_db
from app.models.user import User
from app.models.channel import Channel, ChannelCredential
from app.schemas.channel import ChannelCreate, ChannelResponse, ChannelTestResponse
from app.core.deps import get_current_active_user
from app.core.security import encrypt_sensitive_data
from app.services.channel_factory import ChannelFactory

router = APIRouter()


@router.post("", response_model=ChannelResponse, status_code=status.HTTP_201_CREATED)
async def create_channel(
    channel_data: ChannelCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Create a new channel."""
    # Create channel
    channel = Channel(
        name=channel_data.name,
        channel_type=channel_data.channel_type,
        description=channel_data.description,
        is_active=channel_data.is_active
    )
    db.add(channel)
    db.flush()
    
    # Create and encrypt credentials
    for cred_data in channel_data.credentials:
        encrypted_value = encrypt_sensitive_data(cred_data.credential_value)
        credential = ChannelCredential(
            channel_id=channel.id,
            credential_key=cred_data.credential_key,
            credential_value_encrypted=encrypted_value
        )
        db.add(credential)
    
    db.commit()
    db.refresh(channel)
    
    return channel


@router.get("", response_model=List[ChannelResponse])
async def list_channels(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """List all channels."""
    channels = db.query(Channel).all()
    return channels


@router.get("/{channel_id}", response_model=ChannelResponse)
async def get_channel(
    channel_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get a channel by ID."""
    channel = db.query(Channel).filter(Channel.id == channel_id).first()
    if not channel:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Channel not found"
        )
    return channel


@router.post("/{channel_id}/test", response_model=ChannelTestResponse)
async def test_channel(
    channel_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Test channel connection."""
    channel = db.query(Channel).filter(Channel.id == channel_id).first()
    if not channel:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Channel not found"
        )
    
    try:
        channel_service = ChannelFactory.create_channel_service(channel, db)
        if not channel_service:
            return ChannelTestResponse(
                success=False,
                message=f"Channel type {channel.channel_type} not supported"
            )
        
        result = await channel_service.test_connection()
        return ChannelTestResponse(
            success=result.get("success", False),
            message=result.get("error"),
            data=result
        )
    except Exception as e:
        return ChannelTestResponse(
            success=False,
            message=str(e)
        )


@router.patch("/{channel_id}/activate", response_model=ChannelResponse)
async def activate_channel(
    channel_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Activate a channel."""
    channel = db.query(Channel).filter(Channel.id == channel_id).first()
    if not channel:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Channel not found"
        )
    
    channel.is_active = True
    db.commit()
    db.refresh(channel)
    return channel


@router.patch("/{channel_id}/deactivate", response_model=ChannelResponse)
async def deactivate_channel(
    channel_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Deactivate a channel."""
    channel = db.query(Channel).filter(Channel.id == channel_id).first()
    if not channel:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Channel not found"
        )
    
    channel.is_active = False
    db.commit()
    db.refresh(channel)
    return channel
