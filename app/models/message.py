"""
Message models for tracking sent messages.
"""
from sqlalchemy import Column, Integer, String, Text, Enum, DateTime, ForeignKey, JSON, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from app.db.base import Base


class MessageStatus(str, enum.Enum):
    """Message delivery status."""
    PENDING = "pending"
    SENT = "sent"
    DELIVERED = "delivered"
    FAILED = "failed"
    BOUNCED = "bounced"


class Message(Base):
    """Message model for tracking sent messages."""
    
    __tablename__ = "messages"
    
    id = Column(Integer, primary_key=True, index=True)
    channel_id = Column(Integer, ForeignKey("channels.id"), nullable=False, index=True)
    template_id = Column(Integer, ForeignKey("message_templates.id"), nullable=True)
    recipient = Column(String(255), nullable=False, index=True)  # email, phone, LinkedIn ID
    subject = Column(String(500), nullable=True)
    body = Column(Text, nullable=False)
    status = Column(Enum(MessageStatus), default=MessageStatus.PENDING, nullable=False, index=True)
    external_message_id = Column(String(255), nullable=True, index=True)  # ID from channel provider
    metadata = Column(JSON, nullable=True)  # Additional channel-specific data
    error_message = Column(Text, nullable=True)
    sent_at = Column(DateTime(timezone=True), nullable=True)
    delivered_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    channel = relationship("Channel", back_populates="messages")
    template = relationship("MessageTemplate", back_populates="messages")


class MessageTemplate(Base):
    """Template model for reusable message templates."""
    
    __tablename__ = "message_templates"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True, index=True)
    channel_type = Column(String(50), nullable=False, index=True)  # whatsapp, email, linkedin
    subject = Column(String(500), nullable=True)
    body_template = Column(Text, nullable=False)  # Jinja2 template
    variables = Column(JSON, nullable=True)  # Available template variables
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    messages = relationship("Message", back_populates="template")
