"""
Email channel implementation using SMTP.
"""
from typing import Dict, Any, Optional
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import aiosmtplib
from jinja2 import Template
from app.channels.base_channel import BaseChannel, SendMessageRequest, SendMessageResponse
from app.models.channel import ChannelType
from app.models.message import MessageStatus
from app.core.config import settings


class EmailService(BaseChannel):
    """Email channel service using SMTP."""
    
    def __init__(self, channel_id: int, credentials: Dict[str, str]):
        super().__init__(channel_id, credentials)
        self.smtp_host = self.get_credential("smtp_host") or settings.SMTP_HOST
        self.smtp_port = int(self.get_credential("smtp_port") or settings.SMTP_PORT)
        self.smtp_user = self.get_credential("smtp_user") or settings.SMTP_USER
        self.smtp_password = self.get_credential("smtp_password") or settings.SMTP_PASSWORD
        self.smtp_use_tls = self.get_credential("smtp_use_tls", "true").lower() == "true"
        self.email_from = self.get_credential("email_from") or settings.EMAIL_FROM
    
    @property
    def channel_type(self) -> ChannelType:
        return ChannelType.EMAIL
    
    async def send_message(self, request: SendMessageRequest) -> SendMessageResponse:
        """Send email via SMTP."""
        try:
            if not all([self.smtp_host, self.smtp_user, self.smtp_password, self.email_from]):
                return SendMessageResponse(
                    success=False,
                    status=MessageStatus.FAILED,
                    error="SMTP configuration incomplete"
                )
            
            # Create message
            message = MIMEMultipart("alternative")
            message["From"] = self.email_from
            message["To"] = request.recipient
            if request.subject:
                message["Subject"] = request.subject
            
            # Add body (support HTML if provided in metadata)
            body_text = request.body
            if request.metadata and request.metadata.get("html_body"):
                part1 = MIMEText(body_text, "plain")
                part2 = MIMEText(request.metadata["html_body"], "html")
                message.attach(part1)
                message.attach(part2)
            else:
                message.attach(MIMEText(body_text, "plain"))
            
            # Send email
            await aiosmtplib.send(
                message,
                hostname=self.smtp_host,
                port=self.smtp_port,
                username=self.smtp_user,
                password=self.smtp_password,
                use_tls=self.smtp_use_tls,
            )
            
            # Generate a simple message ID (in production, use UUID)
            import hashlib
            message_id = hashlib.md5(
                f"{request.recipient}{request.body}{request.subject}".encode()
            ).hexdigest()
            
            return SendMessageResponse(
                success=True,
                message_id=message_id,
                status=MessageStatus.SENT,
                metadata={
                    "recipient": request.recipient,
                    "subject": request.subject
                }
            )
        
        except Exception as e:
            return SendMessageResponse(
                success=False,
                status=MessageStatus.FAILED,
                error=str(e)
            )
    
    async def validate_credentials(self) -> bool:
        """Validate SMTP credentials by attempting connection."""
        try:
            if not all([self.smtp_host, self.smtp_user, self.smtp_password]):
                return False
            
            smtp = aiosmtplib.SMTP(
                hostname=self.smtp_host,
                port=self.smtp_port,
                use_tls=self.smtp_use_tls
            )
            await smtp.connect()
            await smtp.login(self.smtp_user, self.smtp_password)
            await smtp.quit()
            return True
        except Exception:
            return False
    
    async def get_message_status(self, external_message_id: str) -> MessageStatus:
        """
        Get email message status.
        Note: SMTP doesn't provide delivery status by default.
        For production, consider using services like SendGrid, Mailgun, etc.
        """
        # SMTP doesn't provide message status tracking
        # In production, use a service that provides webhooks
        return MessageStatus.SENT
    
    async def test_connection(self) -> Dict[str, Any]:
        """Test SMTP connection."""
        try:
            is_valid = await self.validate_credentials()
            if is_valid:
                return {
                    "success": True,
                    "smtp_host": self.smtp_host,
                    "smtp_port": self.smtp_port,
                    "email_from": self.email_from
                }
            else:
                return {
                    "success": False,
                    "error": "Invalid SMTP credentials or connection failed"
                }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
