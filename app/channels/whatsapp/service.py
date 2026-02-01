"""
WhatsApp channel implementation using Twilio API.
"""
from typing import Dict, Any, Optional
from twilio.rest import Client
from twilio.base.exceptions import TwilioException
from app.channels.base_channel import BaseChannel, SendMessageRequest, SendMessageResponse
from app.models.channel import ChannelType
from app.models.message import MessageStatus
from app.core.config import settings


class WhatsAppService(BaseChannel):
    """WhatsApp channel service using Twilio."""
    
    def __init__(self, channel_id: int, credentials: Dict[str, str]):
        super().__init__(channel_id, credentials)
        self.client = None
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize Twilio client with credentials."""
        account_sid = self.get_credential("account_sid") or settings.TWILIO_ACCOUNT_SID
        auth_token = self.get_credential("auth_token") or settings.TWILIO_AUTH_TOKEN
        
        if not account_sid or not auth_token:
            raise ValueError("Twilio credentials not found")
        
        self.client = Client(account_sid, auth_token)
    
    @property
    def channel_type(self) -> ChannelType:
        return ChannelType.WHATSAPP
    
    async def send_message(self, request: SendMessageRequest) -> SendMessageResponse:
        """Send WhatsApp message via Twilio."""
        try:
            whatsapp_number = self.get_credential("whatsapp_number") or settings.TWILIO_WHATSAPP_NUMBER
            if not whatsapp_number:
                return SendMessageResponse(
                    success=False,
                    status=MessageStatus.FAILED,
                    error="WhatsApp number not configured"
                )
            
            # Format recipient number (ensure it starts with whatsapp:)
            recipient = request.recipient
            if not recipient.startswith("whatsapp:"):
                recipient = f"whatsapp:{recipient}"
            
            # Send message
            message = self.client.messages.create(
                body=request.body,
                from_=f"whatsapp:{whatsapp_number}",
                to=recipient
            )
            
            return SendMessageResponse(
                success=True,
                message_id=message.sid,
                status=MessageStatus.SENT,
                metadata={
                    "twilio_sid": message.sid,
                    "status": message.status,
                    "date_created": message.date_created.isoformat() if message.date_created else None
                }
            )
        
        except TwilioException as e:
            return SendMessageResponse(
                success=False,
                status=MessageStatus.FAILED,
                error=str(e)
            )
        except Exception as e:
            return SendMessageResponse(
                success=False,
                status=MessageStatus.FAILED,
                error=f"Unexpected error: {str(e)}"
            )
    
    async def validate_credentials(self) -> bool:
        """Validate Twilio credentials."""
        try:
            if not self.client:
                return False
            # Try to fetch account info
            account = self.client.api.accounts(self.client.account_sid).fetch()
            return account is not None
        except Exception:
            return False
    
    async def get_message_status(self, external_message_id: str) -> MessageStatus:
        """Get WhatsApp message status from Twilio."""
        try:
            message = self.client.messages(external_message_id).fetch()
            
            status_map = {
                "queued": MessageStatus.PENDING,
                "sent": MessageStatus.SENT,
                "delivered": MessageStatus.DELIVERED,
                "failed": MessageStatus.FAILED,
                "undelivered": MessageStatus.FAILED,
            }
            
            return status_map.get(message.status.lower(), MessageStatus.PENDING)
        
        except Exception:
            return MessageStatus.FAILED
    
    async def test_connection(self) -> Dict[str, Any]:
        """Test Twilio connection."""
        try:
            is_valid = await self.validate_credentials()
            if is_valid:
                account = self.client.api.accounts(self.client.account_sid).fetch()
                return {
                    "success": True,
                    "account_sid": account.sid,
                    "friendly_name": account.friendly_name,
                    "status": account.status
                }
            else:
                return {
                    "success": False,
                    "error": "Invalid credentials"
                }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
