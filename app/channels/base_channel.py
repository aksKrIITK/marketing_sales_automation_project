"""
Abstract base class for all communication channels.
This ensures loose coupling and makes it easy to add new channels.
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
from pydantic import BaseModel
from app.models.channel import ChannelType
from app.models.message import MessageStatus


class SendMessageRequest(BaseModel):
    """Standard request model for sending messages."""
    recipient: str
    subject: Optional[str] = None
    body: str
    metadata: Optional[Dict[str, Any]] = None


class SendMessageResponse(BaseModel):
    """Standard response model for sending messages."""
    success: bool
    message_id: Optional[str] = None
    status: MessageStatus
    error: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class BaseChannel(ABC):
    """
    Abstract base class for all communication channels.
    
    All channel implementations must inherit from this class and implement
    the abstract methods. This ensures consistency and loose coupling.
    """
    
    def __init__(self, channel_id: int, credentials: Dict[str, str]):
        """
        Initialize channel with ID and decrypted credentials.
        
        Args:
            channel_id: Database ID of the channel
            credentials: Dictionary of decrypted credential key-value pairs
        """
        self.channel_id = channel_id
        self.credentials = credentials
    
    @property
    @abstractmethod
    def channel_type(self) -> ChannelType:
        """Return the channel type enum."""
        pass
    
    @abstractmethod
    async def send_message(self, request: SendMessageRequest) -> SendMessageResponse:
        """
        Send a message through this channel.
        
        Args:
            request: SendMessageRequest with recipient, body, etc.
            
        Returns:
            SendMessageResponse with success status and message ID
        """
        pass
    
    @abstractmethod
    async def validate_credentials(self) -> bool:
        """
        Validate that the channel credentials are correct and working.
        
        Returns:
            True if credentials are valid, False otherwise
        """
        pass
    
    @abstractmethod
    async def get_message_status(self, external_message_id: str) -> MessageStatus:
        """
        Get the current status of a sent message.
        
        Args:
            external_message_id: Message ID from the channel provider
            
        Returns:
            MessageStatus enum value
        """
        pass
    
    @abstractmethod
    async def test_connection(self) -> Dict[str, Any]:
        """
        Test the connection to the channel API.
        
        Returns:
            Dictionary with test results and status
        """
        pass
    
    def get_credential(self, key: str, default: Optional[str] = None) -> Optional[str]:
        """Helper method to get a credential value."""
        return self.credentials.get(key, default)
