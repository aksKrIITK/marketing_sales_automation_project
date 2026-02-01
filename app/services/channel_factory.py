"""
Channel factory for creating channel service instances.
This implements the Factory pattern for loose coupling.
"""
from typing import Dict, Optional
from sqlalchemy.orm import Session
from app.models.channel import Channel, ChannelType, ChannelCredential
from app.channels.base_channel import BaseChannel
from app.channels.whatsapp.service import WhatsAppService
from app.channels.email.service import EmailService
from app.channels.linkedin.service import LinkedInService
from app.core.security import decrypt_sensitive_data


class ChannelFactory:
    """Factory for creating channel service instances."""
    
    _channel_classes: Dict[ChannelType, type] = {
        ChannelType.WHATSAPP: WhatsAppService,
        ChannelType.EMAIL: EmailService,
        ChannelType.LINKEDIN: LinkedInService,
    }
    
    @classmethod
    def create_channel_service(
        cls,
        channel: Channel,
        db: Session
    ) -> Optional[BaseChannel]:
        """
        Create a channel service instance from a Channel model.
        
        Args:
            channel: Channel database model
            db: Database session
            
        Returns:
            Channel service instance or None if channel type not supported
        """
        if channel.channel_type not in cls._channel_classes:
            return None
        
        # Get and decrypt credentials
        credentials = {}
        for cred in channel.credentials:
            try:
                decrypted_value = decrypt_sensitive_data(cred.credential_value_encrypted)
                credentials[cred.credential_key] = decrypted_value
            except Exception as e:
                # Log error but continue
                print(f"Error decrypting credential {cred.credential_key}: {e}")
        
        # Create service instance
        channel_class = cls._channel_classes[channel.channel_type]
        return channel_class(channel.id, credentials)
    
    @classmethod
    def register_channel(cls, channel_type: ChannelType, channel_class: type):
        """
        Register a new channel type.
        This allows extending the system with new channels dynamically.
        
        Args:
            channel_type: Channel type enum
            channel_class: Channel service class (must inherit from BaseChannel)
        """
        if not issubclass(channel_class, BaseChannel):
            raise ValueError(f"Channel class must inherit from BaseChannel")
        cls._channel_classes[channel_type] = channel_class
