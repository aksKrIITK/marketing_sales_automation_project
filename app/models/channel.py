"""
Channel models for managing communication channels.
"""
from sqlalchemy import Column, Integer, String, Enum, Boolean, DateTime, Text, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from app.db.base import Base


class ChannelType(str, enum.Enum):
    """Supported channel types."""
    WHATSAPP = "whatsapp"
    EMAIL = "email"
    LINKEDIN = "linkedin"
    # Add more channels here as needed


class Channel(Base):
    """Channel model representing a communication channel."""
    
    __tablename__ = "channels"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, index=True)
    channel_type = Column(Enum(ChannelType), nullable=False, index=True)
    is_active = Column(Boolean, default=True, nullable=False)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    credentials = relationship("ChannelCredential", back_populates="channel", cascade="all, delete-orphan")
    messages = relationship("Message", back_populates="channel")


class ChannelCredential(Base):
    """Encrypted credentials for channel API access."""
    
    __tablename__ = "channel_credentials"
    
    id = Column(Integer, primary_key=True, index=True)
    channel_id = Column(Integer, ForeignKey("channels.id"), nullable=False)
    credential_key = Column(String(100), nullable=False)  # e.g., "api_key", "access_token"
    credential_value_encrypted = Column(Text, nullable=False)  # Encrypted value
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    channel = relationship("Channel", back_populates="credentials")
