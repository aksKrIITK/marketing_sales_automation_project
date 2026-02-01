"""
Message routes.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.db.session import get_db
from app.models.user import User
from app.schemas.message import MessageCreate, MessageResponse, MessageListResponse
from app.core.deps import get_current_active_user
from app.services.message_service import MessageService

router = APIRouter()


@router.post("", response_model=MessageResponse, status_code=status.HTTP_201_CREATED)
async def send_message(
    message_data: MessageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Send a message through a channel."""
    message_service = MessageService(db)
    try:
        message = await message_service.send_message(
            channel_id=message_data.channel_id,
            recipient=message_data.recipient,
            body=message_data.body,
            subject=message_data.subject,
            metadata=message_data.metadata
        )
        return message
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to send message: {str(e)}"
        )


@router.get("/{message_id}", response_model=MessageResponse)
async def get_message(
    message_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get a message by ID."""
    message_service = MessageService(db)
    message = message_service.get_message(message_id)
    if not message:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found"
        )
    return message


@router.get("/channel/{channel_id}", response_model=MessageListResponse)
async def get_messages_by_channel(
    channel_id: int,
    limit: int = 100,
    offset: int = 0,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get messages for a channel."""
    message_service = MessageService(db)
    messages = message_service.get_messages_by_channel(channel_id, limit, offset)
    
    return MessageListResponse(
        messages=messages,
        total=len(messages),
        limit=limit,
        offset=offset
    )


@router.post("/{message_id}/update-status", response_model=MessageResponse)
async def update_message_status(
    message_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Update message status by checking with channel provider."""
    message_service = MessageService(db)
    message = await message_service.update_message_status(message_id)
    if not message:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found"
        )
    return message
