"""
SMS Service - Send alerts via Fast2SMS API.
"""
from typing import Optional, Dict, Any, List
from datetime import datetime
import httpx

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class SMSService:
    """Service for sending SMS notifications via Fast2SMS API."""
    
    BASE_URL = "https://www.fast2sms.com/dev/bulkV2"
    
    def __init__(self):
        """Initialize SMS service with Fast2SMS credentials."""
        self.api_key = settings.FAST2SMS_API_KEY
        self.timeout = httpx.Timeout(10.0)
        self.headers = {
            "authorization": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded"
        } if self.api_key else {}
    
async def send_alert(
    self,
    phone_number: str,
    message: str,
    sender_id: Optional[str] = None
) -> bool:
    """
    Send a single SMS alert.
    
    Args:
        phone_number: Recipient phone number (with country code, e.g., +91XXXXXXXXXX)
        message: SMS message content
        sender_id: Sender identification (defaults to settings)
        
    Returns:
        True if sent successfully, False otherwise
    """
    if sender_id is None:
        sender_id = settings.FAST2SMS_SENDER_ID
    
    if not self.api_key:
        logger.warning("fast2sms_api_key_not_configured")
        return False
        """
        Send a single SMS alert.
        
        Args:
            phone_number: Recipient phone number (with country code, e.g., +91XXXXXXXXXX)
            message: SMS message content
            sender_id: Sender identification
            
        Returns:
            True if sent successfully, False otherwise
        """
        if not self.api_key:
            logger.warning("fast2sms_api_key_not_configured")
            return False
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                payload = {
                    "route": "q",  # Quality route
                    "message": message,
                    "numbers": phone_number,
                    "sender_id": sender_id
                }
                
                response = await client.post(
                    self.BASE_URL,
                    headers=self.headers,
                    data=payload
                )
                response.raise_for_status()
                result = response.json()
                
                if result.get("return"):
                    logger.info(
                        "sms_sent_successfully",
                        phone_number=self._mask_phone(phone_number),
                        request_id=result.get("request_id")
                    )
                    return True
                else:
                    logger.error(
                        "sms_send_failed",
                        phone_number=self._mask_phone(phone_number),
                        error=result.get("message", "Unknown error")
                    )
                    return False
                    
        except httpx.HTTPError as e:
            logger.error(
                "sms_http_error",
                phone_number=self._mask_phone(phone_number),
                error=str(e)
            )
            return False
        except Exception as e:
            logger.error(
                "sms_unexpected_error",
                phone_number=self._mask_phone(phone_number),
                error=str(e)
            )
            return False
    
    async def send_bulk_alerts(
        self,
        phone_numbers: List[str],
        message: str,
        sender_id: str = "SentinelOS"
    ) -> Dict[str, bool]:
        """
        Send SMS alerts to multiple recipients.
        
        Args:
            phone_numbers: List of recipient phone numbers
            message: SMS message content
            sender_id: Sender identification
            
        Returns:
            Dictionary mapping phone numbers to send status
        """
        if not self.api_key:
            logger.warning("fast2sms_api_key_not_configured")
            return {phone: False for phone in phone_numbers}
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                # Combine all numbers with comma
                numbers_str = ",".join(phone_numbers)
                payload = {
                    "route": "q",
                    "message": message,
                    "numbers": numbers_str,
                    "sender_id": sender_id
                }
                
                response = await client.post(
                    self.BASE_URL,
                    headers=self.headers,
                    data=payload
                )
                response.raise_for_status()
                result = response.json()
                
                if result.get("return"):
                    logger.info(
                        "bulk_sms_sent",
                        count=len(phone_numbers),
                        request_id=result.get("request_id")
                    )
                    return {phone: True for phone in phone_numbers}
                else:
                    logger.error(
                        "bulk_sms_failed",
                        count=len(phone_numbers),
                        error=result.get("message", "Unknown error")
                    )
                    return {phone: False for phone in phone_numbers}
                    
        except httpx.HTTPError as e:
            logger.error("bulk_sms_http_error", error=str(e))
            return {phone: False for phone in phone_numbers}
        except Exception as e:
            logger.error("bulk_sms_unexpected_error", error=str(e))
            return {phone: False for phone in phone_numbers}
    
    async def send_prediction_alert(
        self,
        phone_number: str,
        disaster_type: str,
        risk_score: float,
        location_name: str,
        explanation: str
    ) -> bool:
        """
        Send a formatted prediction alert SMS.
        
        Args:
            phone_number: Recipient phone number
            disaster_type: Type of disaster (flood, heatwave, etc.)
            risk_score: Risk score (0-100)
            location_name: Location name
            explanation: Risk explanation
            
        Returns:
            True if sent successfully
        """
        # Format message with character limit for SMS
        message = (
            f"SentinelOS Alert: {disaster_type.upper()}\n"
            f"Location: {location_name}\n"
            f"Risk Level: {risk_score}/100\n"
            f"Details: {explanation[:80]}...\n"
            f"For full details, check your dashboard."
        )
        
        # Truncate if too long (SMS limit ~160 chars for standard, 320 for Unicode)
        if len(message) > 320:
            message = message[:317] + "..."
        
        return await self.send_alert(phone_number, message)
    
    @staticmethod
    def _mask_phone(phone_number: str) -> str:
        """Mask phone number for logging privacy."""
        if len(phone_number) <= 4:
            return "****"
        return phone_number[:-4] + "****"


# Singleton instance
sms_service = SMSService()

__all__ = ["SMSService", "sms_service"]