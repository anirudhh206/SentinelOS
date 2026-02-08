"""
Pydantic schemas for Alert API.
"""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class AlertBase(BaseModel):
    """Base alert schema."""
    location_id: str = Field(..., max_length=100)
    location_name: str = Field(..., max_length=200)
    recipient_type: str = Field(..., pattern="^(citizen|official|ngo)$")
    message: str
    language: str = Field(default="en", max_length=10)
    channel: str = Field(..., pattern="^(sms|email|whatsapp)$")


class AlertCreate(AlertBase):
    """Schema for creating an alert."""
    prediction_id: Optional[int] = None
    recipient_phone: Optional[str] = None
    recipient_email: Optional[str] = None


class AlertUpdate(BaseModel):
    """Schema for updating alert status."""
    status: Optional[str] = Field(None, pattern="^(pending|sent|delivered|failed)$")
    sent_at: Optional[datetime] = None
    delivered_at: Optional[datetime] = None
    user_responded: Optional[bool] = None
    response_text: Optional[str] = None
    response_time: Optional[datetime] = None
    error_message: Optional[str] = None


class AlertResponse(AlertBase):
    """Schema for alert responses."""
    id: int
    prediction_id: Optional[int]
    recipient_phone: Optional[str]
    recipient_email: Optional[str]
    status: str
    sent_at: Optional[datetime]
    delivered_at: Optional[datetime]
    user_responded: bool
    response_text: Optional[str]
    provider_message_id: Optional[str]
    error_message: Optional[str]
    retry_count: int
    created_at: datetime
    updated_at: datetime
    
    model_config = {"from_attributes": True}


class AlertSuppressionCreate(BaseModel):
    """Schema for creating alert suppression log."""
    location_id: str
    location_name: str
    prediction_id: Optional[int] = None
    risk_score: float
    confidence: float
    suppression_reason: str
    explanation: str
    decision_factors: Optional[str] = None
    actions_taken: Optional[str] = None


class AlertSuppressionResponse(BaseModel):
    """Schema for suppression responses."""
    id: int
    location_id: str
    location_name: str
    prediction_id: Optional[int]
    risk_score: float
    confidence: float
    suppression_reason: str
    explanation: str
    decision_factors: Optional[str]
    actions_taken: Optional[str]
    was_correct_decision: Optional[bool]
    actual_outcome: Optional[str]
    created_at: datetime
    
    model_config = {"from_attributes": True}


__all__ = [
    "AlertBase",
    "AlertCreate",
    "AlertUpdate",
    "AlertResponse",
    "AlertSuppressionCreate",
    "AlertSuppressionResponse",
]