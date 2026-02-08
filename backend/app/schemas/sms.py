"""
SMS request/response schemas for API validation.
"""
from pydantic import BaseModel, Field
from typing import Optional, List


class SendSMSRequest(BaseModel):
    """Schema for SMS sending request."""
    phone_number: str = Field(..., description="Recipient phone number with country code")
    message: str = Field(..., min_length=1, max_length=320, description="SMS message")
    sender_id: str = Field(default="SentinelOS", description="Sender ID")


class SendBulkSMSRequest(BaseModel):
    """Schema for bulk SMS sending request."""
    phone_numbers: List[str] = Field(..., description="List of recipient phone numbers")
    message: str = Field(..., min_length=1, max_length=320, description="SMS message")
    sender_id: str = Field(default="SentinelOS", description="Sender ID")


class SendPredictionAlertRequest(BaseModel):
    """Schema for prediction alert SMS request."""
    phone_number: str = Field(..., description="Recipient phone number")
    disaster_type: str = Field(..., description="Type of disaster")
    risk_score: float = Field(..., ge=0, le=100, description="Risk score (0-100)")
    location_name: str = Field(..., description="Location name")
    explanation: str = Field(..., max_length=200, description="Brief risk explanation")


class SMSResponse(BaseModel):
    """Schema for SMS sending response."""
    success: bool = Field(..., description="Whether SMS was sent successfully")
    message: str = Field(..., description="Response message")
    request_id: Optional[str] = Field(None, description="Fast2SMS request ID if available")


class BulkSMSResponse(BaseModel):
    """Schema for bulk SMS sending response."""
    total: int = Field(..., description="Total SMS requests")
    successful: int = Field(..., description="Number of successful sends")
    failed: int = Field(..., description="Number of failed sends")
    details: dict = Field(..., description="Per-phone-number status")
