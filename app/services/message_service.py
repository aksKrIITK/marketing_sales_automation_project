"""
Message service for handling message operations.
"""
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.models.message import Message, MessageStatus
from app.models.channel import Channel
from app.services.channel_factory import ChannelFactory
from app.channels.base_channel import SendMessageRequest, SendMessageResponse
from datetime import datetime


class MessageService:
    """Service for managing messages."""
    
    def __init__(self, db: Session):
        self.db = db
    
    async def send_message(
        self,
        channel_id: int,
        recipient: str,
        body: str,
        subject: Optional[str] = None,
        metadata: Optional[dict] = None
    ) -> Message:
        """
        Send a message through a channel.
        
        Args:
            channel_id: ID of the channel to use
            recipient: Recipient address/ID
            body: Message body
            subject: Optional subject
            metadata: Optional metadata
            
        Returns:
            Message database model
        """
        # Get channel
        channel = self.db.query(Channel).filter(Channel.id == channel_id).first()
        if not channel:
            raise ValueError(f"Channel {channel_id} not found")
        
        if not channel.is_active:
            raise ValueError(f"Channel {channel_id} is not active")
        
        # Create message record
        message = Message(
            channel_id=channel_id,
            recipient=recipient,
            subject=subject,
            body=body,
            status=MessageStatus.PENDING,
            metadata=metadata
        )
        self.db.add(message)
        self.db.flush()  # Get message ID
        
        try:
            # Create channel service
            channel_service = ChannelFactory.create_channel_service(channel, self.db)
            if not channel_service:
                raise ValueError(f"Channel type {channel.channel_type} not supported")
            
            # Send message
            request = SendMessageRequest(
                recipient=recipient,
                subject=subject,
                body=body,
                metadata=metadata
            )
            
            response: SendMessageResponse = await channel_service.send_message(request)
            
            # Update message record
            message.status = response.status
            message.external_message_id = response.message_id
            message.error_message = response.error
            if response.metadata:
                if message.metadata:
                    message.metadata.update(response.metadata)
                else:
                    message.metadata = response.metadata
            
            if response.success:
                message.sent_at = datetime.utcnow()
            else:
                message.status = MessageStatus.FAILED
            
            self.db.commit()
            return message
        
        except Exception as e:
            message.status = MessageStatus.FAILED
            message.error_message = str(e)
            self.db.commit()
            raise
    
    def get_message(self, message_id: int) -> Optional[Message]:
        """Get a message by ID."""
        return self.db.query(Message).filter(Message.id == message_id).first()
    
    def get_messages_by_channel(
        self,
        channel_id: int,
        limit: int = 100,
        offset: int = 0
    ) -> List[Message]:
        """Get messages for a channel."""
        return (
            self.db.query(Message)
            .filter(Message.channel_id == channel_id)
            .order_by(desc(Message.created_at))
            .offset(offset)
            .limit(limit)
            .all()
        )
    
    async def update_message_status(
        self,
        message_id: int,
        external_message_id: Optional[str] = None
    ) -> Optional[Message]:
        """
        Update message status by checking with channel provider.
        
        Args:
            message_id: Database message ID
            external_message_id: External message ID from channel provider
            
        Returns:
            Updated message or None if not found
        """
        message = self.get_message(message_id)
        if not message:
            return None
        
        if not message.external_message_id and external_message_id:
            message.external_message_id = external_message_id
        
        if not message.external_message_id:
            return message
        
        # Get channel and service
        channel = self.db.query(Channel).filter(Channel.id == message.channel_id).first()
        if not channel:
            return message
        
        channel_service = ChannelFactory.create_channel_service(channel, self.db)
        if not channel_service:
            return message
        
        # Get status from channel
        try:
            status = await channel_service.get_message_status(message.external_message_id)
            message.status = status
            
            if status == MessageStatus.DELIVERED:
                message.delivered_at = datetime.utcnow()
            
            self.db.commit()
        except Exception as e:
            message.error_message = str(e)
            self.db.commit()
        
        return message
